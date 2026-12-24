#!/usr/bin/env bash
get_active_qdisc() {
  local iface="${1:-}"
  [[ -n "$iface" ]] || return 1
  command_exists tc || return 1
  tc qdisc show dev "$iface" 2>/dev/null | awk '$1=="qdisc" && $4=="root" {print $2; exit}'
}

core_network() {
  local sysctl_file="${VPSINIT_NETWORK_SYSCTL_FILE:-/etc/sysctl.d/99-network-tuning.conf}"
  cat > "$sysctl_file" <<'SYS'
net.core.default_qdisc=fq
net.ipv4.tcp_congestion_control=bbr
SYS
  sysctl --system >/dev/null
  local cc qdisc iface active_qdisc=""
  cc=$(sysctl -n net.ipv4.tcp_congestion_control 2>/dev/null || true)
  qdisc=$(sysctl -n net.core.default_qdisc 2>/dev/null || true)
  iface="${DEFAULT_INTERFACE:-$(get_default_interface 2>/dev/null || true)}"
  if [[ "$qdisc" == "fq" && -n "$iface" ]] && command_exists tc; then
    active_qdisc="$(get_active_qdisc "$iface" || true)"
    if [[ -n "$active_qdisc" && "$active_qdisc" != "fq" && "$active_qdisc" != "noqueue" && "$active_qdisc" != "noop" ]]; then
      if tc qdisc replace dev "$iface" root fq 2>/dev/null; then
        active_qdisc="$(get_active_qdisc "$iface" || true)"
      else
        log_warn "无法立即将网卡 ${iface} 的活动 qdisc 切换为 fq（当前：${active_qdisc}）；重启后将按 default_qdisc=fq 生效。"
      fi
    fi
  fi
  [[ "$cc" == "bbr" ]] || log_warn "BBR 当前未显示为 bbr（内核/虚拟化可能限制），最终验收会再次检查。"
  log_ok "网络调优: congestion_control=${cc:-unknown}, default_qdisc=${qdisc:-unknown}${active_qdisc:+, active_qdisc(${iface})=${active_qdisc}}"
}
