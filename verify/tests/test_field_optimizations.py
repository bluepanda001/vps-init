"""Regression tests for v1.5.2 field-tested optimizations; no live VPS access."""
import contextlib
import importlib.util
import io
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
cf_spec = importlib.util.spec_from_file_location('cf_mod', ROOT / 'modules/cloudflare/cloudflare.py')
cf_mod = importlib.util.module_from_spec(cf_spec)
cf_spec.loader.exec_module(cf_mod)


class FieldOptimizations(unittest.TestCase):
    def test_reinstall_confhome_is_pinned_to_immutable_commit(self):
        with tempfile.TemporaryDirectory() as td:
            sample = Path(td) / 'reinstall.sh'
            sample.write_text(
                '#!/usr/bin/env sh\n'
                'confhome=https://raw.githubusercontent.com/bin456789/reinstall/main\n'
                'confhome_cn=https://cnb.cool/bin456789/reinstall/-/git/raw/main\n'
                'echo "Password: $password"\n'
            )
            commit = '2bcbc96100fe733bf9a16d609f799246f62666e5'
            script = f'''set -Eeuo pipefail
source lib/common.sh
source lib/wizard.sh
patch_pinned_reinstall_script "{sample}" "bin456789/reinstall" "{commit}"
'''
            res = subprocess.run(['bash', '-c', script], cwd=ROOT, text=True, capture_output=True)
            self.assertEqual(res.returncode, 0, res.stderr)
            patched = sample.read_text()
            self.assertIn(f'confhome=https://raw.githubusercontent.com/bin456789/reinstall/{commit}', patched)
            self.assertIn(f'confhome_cn=https://cnb.cool/bin456789/reinstall/-/git/raw/{commit}', patched)
            self.assertNotIn('/reinstall/main', patched)
            self.assertIn('echo "Password: [hidden]"', patched)

    def test_reinstall_confhome_patch_fails_closed_when_upstream_format_changes(self):
        with tempfile.TemporaryDirectory() as td:
            sample = Path(td) / 'reinstall.sh'
            sample.write_text('#!/usr/bin/env sh\nconfhome=https://example.invalid/main\n')
            script = f'''set -Eeuo pipefail
source lib/common.sh
source lib/wizard.sh
patch_pinned_reinstall_script "{sample}" "bin456789/reinstall" "2bcbc96100fe733bf9a16d609f799246f62666e5"
'''
            res = subprocess.run(['bash', '-c', script], cwd=ROOT, text=True, capture_output=True)
            self.assertNotEqual(res.returncode, 0)
            self.assertIn('无法将 reinstall.sh 的 confhome 固定到提交', res.stderr)

    def test_cf_ws_dns_and_https_verify_retry_on_propagation_delay(self):
        with tempfile.TemporaryDirectory() as td:
            count_dns = Path(td) / 'dns_count'
            count_https = Path(td) / 'https_count'
            script = f'''set -Eeuo pipefail
source lib/common.sh
source verify/verify.sh
CF_WS_DOMAIN=edge.example.com
SERVER_IP=203.0.113.10
XUI_WEB_BASE_PATH=/zhg/
VPSINIT_CF_WS_VERIFY_RETRIES=4
VPSINIT_CF_WS_VERIFY_INTERVAL=0
getent() {{
  local n=0
  [[ -f "{count_dns}" ]] && n=$(cat "{count_dns}")
  n=$((n + 1))
  echo "$n" > "{count_dns}"
  if (( n < 3 )); then
    return 2
  fi
  echo "172.67.195.209  STREAM edge.example.com"
}}
curl() {{
  local n=0
  [[ -f "{count_https}" ]] && n=$(cat "{count_https}")
  n=$((n + 1))
  echo "$n" > "{count_https}"
  if (( n < 2 )); then
    return 6
  fi
  return 0
}}
verify_cf_ws_dns_is_proxied
verify_cf_ws_public_https
'''
            res = subprocess.run(['bash', '-c', script], cwd=ROOT, text=True, capture_output=True)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(count_dns.read_text().strip(), '3')
            self.assertEqual(count_https.read_text().strip(), '2')

    def test_cf_ws_dns_verify_fails_when_still_pointing_to_origin_ip(self):
        script = '''set -Eeuo pipefail
source lib/common.sh
source verify/verify.sh
CF_WS_DOMAIN=edge.example.com
SERVER_IP=203.0.113.10
VPSINIT_CF_WS_VERIFY_RETRIES=2
VPSINIT_CF_WS_VERIFY_INTERVAL=0
getent() { echo "203.0.113.10  STREAM edge.example.com"; }
verify_cf_ws_dns_is_proxied
'''
        res = subprocess.run(['bash', '-c', script], cwd=ROOT, text=True, capture_output=True)
        self.assertNotEqual(res.returncode, 0)

    def test_core_network_replaces_active_fq_codel_with_fq(self):
        with tempfile.TemporaryDirectory() as td:
            tc_log = Path(td) / 'tc.log'
            state = Path(td) / 'qdisc_state'
            sysctl_out = Path(td) / '99-network-tuning.conf'
            state.write_text('fq_codel')
            script = f'''set -Eeuo pipefail
source lib/common.sh
source core/network.sh
DEFAULT_INTERFACE=ens3
VPSINIT_NETWORK_SYSCTL_FILE="{sysctl_out}"
sysctl() {{
  if [[ "$1" == "--system" ]]; then return 0; fi
  case "$2" in
    net.ipv4.tcp_congestion_control) echo bbr ;;
    net.core.default_qdisc) echo fq ;;
  esac
}}
command_exists() {{ [[ "$1" == tc ]]; }}
tc() {{
  echo "$*" >> "{tc_log}"
  if [[ "$1" == qdisc && "$2" == show ]]; then
    echo "qdisc $(/bin/cat "{state}") 0: root refcnt 2"
  elif [[ "$1" == qdisc && "$2" == replace ]]; then
    echo fq > "{state}"
  fi
}}
core_network
'''
            res = subprocess.run(['bash', '-c', script], cwd=ROOT, text=True, capture_output=True)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn('net.core.default_qdisc=fq', sysctl_out.read_text())
            self.assertIn('qdisc replace dev ens3 root fq', tc_log.read_text())
            self.assertIn('active_qdisc(ens3)=fq', res.stdout)

    def test_cloudflare_verify_checks_dns_records_access(self):
        calls = []

        def fake_call(method, path, body=None):
            calls.append((method, path))
            if path.startswith('/zones?'):
                return {'success': True, 'result': [{'id': 'zone123'}]}
            if path == '/zones/zone123/dns_records?per_page=1':
                return {'success': True, 'result': []}
            raise AssertionError(f'unexpected call: {method} {path}')

        with patch.object(cf_mod, 'call', side_effect=fake_call):
            with patch('sys.argv', ['cloudflare.py', 'verify', '--zone', 'example.com']), \
                 contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(cf_mod.main(), 0)
            payload = json.loads(out.getvalue())
            self.assertTrue(payload['ok'])
            self.assertTrue(payload['dns_access'])
            self.assertEqual(calls[1], ('GET', '/zones/zone123/dns_records?per_page=1'))

    def test_cloudflare_verify_fails_with_auth_code_when_dns_permission_missing(self):
        def fake_call(method, path, body=None):
            if path.startswith('/zones?'):
                return {'success': True, 'result': [{'id': 'zone123'}]}
            raise cf_mod.CloudflareAuthError('Cloudflare HTTP 403')

        with patch.object(cf_mod, 'call', side_effect=fake_call):
            with patch('sys.argv', ['cloudflare.py', 'verify', '--zone', 'example.com']), \
                 contextlib.redirect_stderr(io.StringIO()) as err:
                self.assertEqual(cf_mod.main(), 10)
            self.assertIn('403', err.getvalue())

    def test_upgrade_system_supports_non_interactive_yes_flag(self):
        script = '''set -Eeuo pipefail
source lib/common.sh
source core/system.sh
require_root() { :; }
confirm() { echo "UNEXPECTED_CONFIRM"; return 1; }
system_reboot_required() { return 1; }
wait_apt_lock() { :; }
apt_get_with_lock_retry() { echo "APT $*"; }
core_system_upgrade --yes
'''
        res = subprocess.run(['bash', '-c', script], cwd=ROOT, text=True, capture_output=True)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertNotIn('UNEXPECTED_CONFIRM', res.stdout)
        self.assertIn('APT update', res.stdout)
        self.assertIn('APT -y upgrade', res.stdout)

    def test_display_info_and_status_include_cf_ws_when_enabled(self):
        with tempfile.TemporaryDirectory() as td:
            cfg = Path(td) / 'config.env'
            cfg.write_text(
                'PROFILE=lucky-reality\n'
                'ROOT_DOMAIN=example.com\n'
                'ENABLE_CF_WS=true\n'
                'ENABLE_DOCKER=true\n'
            )
            script = f'''set -Eeuo pipefail
source lib/common.sh
source lib/validate.sh
source lib/app/deploy.sh
source lib/app/display.sh
STATE_DIR="{td}/state"; STATE_FILE="$STATE_DIR/state.env"; mkdir -p "$STATE_DIR"
REPORT_FILE="{td}/missing-report.txt"
SECRETS_FILE="{td}/missing-secrets.txt"
VPSINIT_VERSION=1.5.2
SERVER_IP=203.0.113.10
CF_WS_DOMAIN=edge.example.com
CF_WS_INTERNAL_PORT=22245
systemctl() {{ echo active; }}
ufw() {{ echo "Status: active"; }}
show_status_summary "{cfg}"
echo "---"
show_info_summary "{cfg}"
'''
            res = subprocess.run(['bash', '-c', script], cwd=ROOT, text=True, capture_output=True)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn('CDN WS Domain     : edge.example.com (Cloudflare proxied)', res.stdout)
            self.assertIn('CDN WS             enabled (edge.example.com)', res.stdout)
            self.assertIn('CDN WS Public     : edge.example.com:443 (Cloudflare proxied)', res.stdout)


if __name__ == '__main__':
    unittest.main()
