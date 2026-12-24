# VPS Init

用于 **Ubuntu 24.04 LTS VPS 自动化初始化、配置与验收**。

V1.3.16 新增可选的 **TCPFit 网络调优**与 **TcpQuality IPv4 三网测速**入口；不会在任何 Profile 中自动运行，第三方入口固定上游 commit，默认 TcpQuality 不跑 IPv6、不上传排名。

V1.3.10 修复 SSH 重复部署把 `ssh.socket` 重启到 systemd 启动次数上限、新连接没有 banner 的问题。端口已经在监听时只发送 SIGHUP；确实要重新绑定端口时，先 `reset-failed` 再重启套接字。V1.3.9 修复已开启安全入口后的 Lucky 重跑。V1.3.8 修复验收地址。V1.3.7 修复同名证书重跑。V1.3.6 仍是稳定性版本：优先修复 SSH 防锁机、Lucky 重跑保护、Docker 配置合并、Cloudflare Token/证书事务安全和 IP 证书身份校验；普通 `apply` 不再顺带执行完整系统升级。

## 一键安装

仓库发布后使用：

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/bluepanda001/vps-init/main/install.sh)
```

也兼容：

```bash
curl -fsSL https://raw.githubusercontent.com/bluepanda001/vps-init/main/install.sh | bash
```

Bootstrap 会先通过 GitHub 的 `/releases/latest` 网页重定向判断是否存在正式 Release，再下载并校验 `SHA256SUMS`。**只有 GitHub 明确返回 404（仓库尚无正式 Release）时才允许首次发布前回退源码归档**；DNS/TLS/网络失败、403/429/5xx、异常重定向、Release 下载失败或 SHA256 校验失败都会直接停止，不会把“探测失败”误判成“没有 Release”。安装到 `/opt/vps-init`，并创建：

```text
/usr/local/bin/vps-init
```

首次没有配置时自动进入安装向导；以后直接：

```bash
vps-init
```

## 中文交互向导

**首次安装且尚无已部署配置时**，向导最前面会询问是否进行一键 DD 重装 Ubuntu 24.04 Minimal。选择「直接开始配置」就跳过 DD，进入安装方式和 Profile 选择。已有配置重新运行向导不会重复询问 DD。随时仍可从独立入口重装：

```bash
vps-init reinstall
```

主菜单也有“系统重装 / 一键 DD”。它使用固定提交的 `bin456789/reinstall`，真正清盘前必须输入大写 `DD`；DD 密码采用隐藏输入，并对上游输出再次统一脱敏，不在终端打印明文密码。若已有 ED25519 authorized key，会保留全部唯一公钥，并把 `vps-main` 优先传入。重启前仍可运行 `bash /root/reinstall.sh reset` 取消。

DD 完成重新 SSH 登录后，再执行 VPS Init 一键命令；新系统会再次出现首次配置选项，选择「直接开始配置」即可继续安装，不会自动进行第二次 DD。若重装前还没有 ED25519 公钥，向导可先收集 vps-main 公钥并传给 DD 安装器，避免重装后无法用原有密钥登录。

安装方式与 Profile：

```text
安装方式：
  1. 快速安装（推荐）
  2. 自定义安装

部署模式：
  1. Base Only
  2. Lucky Web Only（Base + Docker + Lucky + 域名/SSL，无节点）
  3. Reality Only
  4. Lucky + Reality
  5. Nginx + Reality（轻量/高级）
```

快速安装只询问真正必要的信息；自定义安装才展开 URI Path、订阅端口、Reality Target、Docker 等参数。`Base Only` 仍然是纯基础初始化；如果完全不需要代理节点、只是想把 VPS 当 Docker/Web 服务器，则选 `Lucky Web Only`，Docker 默认开启，Lucky 用户名/密码可在部署阶段自定义。带 3x-ui 的 Profile 仍可自定义 3x-ui 管理凭据。所有密码输入均不回显。

**Docker 安装软件源选择（v1.3.24）**：当向导确认要安装 Docker Engine / Compose 时，会另外询问安装软件包来源：

```text
Docker Engine / Compose 安装软件源：
  1. Docker 官方源（download.docker.com）
  2. 国内镜像源（阿里云 mirrors.aliyun.com）
```

选择保存到配置中的 `DOCKER_INSTALL_SOURCE=official|aliyun`，重跑 `vps-init apply` 会沿用选择；旧配置缺少此字段时默认 `official`。阿里云仅镜像 Docker CE 的 Ubuntu apt 软件包和签名密钥，不会修改 Docker Hub 镜像拉取地址，也不会覆盖已有 `/etc/docker/daemon.json` 中的 `registry-mirrors`。从阿里云安装的仍是 Docker CE、Buildx 与 Compose，建议中国大陆网络选择选项 2。

### 重跑与已有配置保护

V1.3.6 起，普通 `vps-init apply` 以“尽量不破坏用户已有配置”为原则：

- SSH 第二终端验证前保留原有认证策略，并启用 10 分钟自动回滚；
- Lucky 只更新 vps-init 自己负责的子规则，用户自行添加的反代、Basic Auth、WAF 等保留；
- Docker `daemon.json` 使用 JSON 合并，不整份覆盖已有 `data-root`、镜像源、网络和 runtime；
- Cloudflare 旧 Token 在新 Token 验证成功前不会删除；
- Lucky 新证书先验证并成功上传，再清理旧证书；
- Reality Only 的旧 IP 证书必须同时匹配当前 IP 和私钥才会复用。

普通 `apply` 只确保依赖包存在，不再执行完整系统升级。需要完整升级时手动运行：

```bash
vps-init upgrade-system
```

## 网络调优 / TCP 测速

V1.3.16 新增独立网络工具入口。它们**不会在 `apply` 或任何 Profile 中自动执行**，只有主动选择时才运行：

```bash
vps-init network-tools
```

TCPFit：

```bash
vps-init tcpfit              # 进入 TCPFit 菜单；选 1 为一键调优
vps-init tcpfit status       # 查看 TCPFit 当前状态
vps-init tcpfit rollback     # 回滚到首次调优前快照
```

VPS Init 固定使用 TCPFit v0.5.9 的审阅提交，并校验上游提供的 SHA256；同时默认设置 `TCPFIT_NO_TELEMETRY=1`，关闭匿名运行计数。TCPFit 会修改 TCP/sysctl、qdisc、BBR/fq 和可能的出向整形，因此保持为显式可选工具，并保留上游完整回滚能力。

TcpQuality 默认按当前使用习惯设置为 **仅 IPv4、北京/上海/广东三地三网、共 9 个节点**，不跑 IPv6，并默认禁止排名上传：

```bash
vps-init tcpquality           # 等同 speed：IPv4 三地三网单线程测速
vps-init tcpquality full      # IPv4 丢包探测 + 三地三网测速
vps-init tcpquality route     # IPv4 三网回程线路识别
vps-init tcpquality gd        # 仅广东三网测速
vps-init tcpquality raw ...   # 高级：显式透传上游参数
```

两个工具均使用固定上游 commit，避免 VPS Init 已发布版本因第三方 `main` 分支变化而静默改变行为。


## Profile

| Profile | 公网 443 | 域名 | 订阅 | Web 前端 |
|---|---|---|---|---|
| `base-only` | 不配置 | 不需要 | 无 | 无 |
| `lucky-web` | Lucky 直接监听 HTTPS :443 | 必须 | 无 | Lucky 图形化 Web Gateway + Docker；不安装节点 |
| `reality-only` | 3x-ui 自带 Xray Reality | 不需要 | IP HTTPS | 无 |
| `lucky-reality` | Nginx Stream SNI 分流 | 必须 | Lucky HTTPS 反代 | Nginx Stream → Reality :1443 / Lucky :8443；`lucky.<domain>/zhg` 管理、`xui.<domain>` 面板、`node.<domain>` 订阅 |
| `nginx-reality` | Nginx Stream SNI 分流 | 必须 | Nginx HTTPS 反代 | Nginx 内部 TLS :8443（轻量/高级） |

**Ubuntu 24.04 Minimal 初始化**默认补齐 `nano`、`vim-tiny`、`git`、`less` 等基础管理工具。主菜单的“手动编辑配置”会优先使用 `$EDITOR` 指定的有效编辑器，否则自动选择可用编辑器；极简系统尚未安装编辑器时会按需安装 `nano`。

**安装向导采用分层选择**：先选择快速安装或自定义安装，再从五种部署方案中选一项；Lucky、Nginx 和 443 复用等依赖自动配置，不再分别询问是否安装节点、再选择网关。自定义模式下，CDN WS、Docker 和高级参数按需询问；高级参数默认跳过，沿用当前 SSH 端口及默认节点/订阅路径。快速模式继续保留原有默认行为。

3x-ui V1.2.3 固定使用 `v3.8.5`，安装器及随后下载的仓库脚本固定到该签名 tag 当前对应的 commit `7ef22f94c950ff09f0870e2295fa65ad5968742c`；release archive 除上游 sidecar 外还会再按项目内置 SHA256 校验。只使用 **3x-ui 自带 Xray**，不会安装第二套独立 Xray。部署时会将 Xray 模板中的 Freedom Protocol Strategy 设为 `UseIPv4v6`，并写入当前 Xray 支持的 `sockopt.domainStrategy`，避免只改面板显示值。

## 3x-ui / Subscription 默认值

面板与订阅 URI 是两个独立设置：

```text
Panel URI Path       /zhg/
Subscription URI    /zhg/（与 Panel URI 独立设置）
```

Clash/Mihomo 默认：

```text
Clash/Mihomo Subscription   ON
Routing                     ON
Auto Detect                 ON
User-Agent Regex            (?i)(clash|mihomo)
JSON Subscription           OFF
```

标准订阅 URL 遇到 Clash/Mihomo User-Agent 会自动返回 YAML；另外也会明确生成独立的 Clash/Mihomo 地址 `https://<host>/clash/<SubID>`，并保留 `/mihomo/<SubID>` 明确端点。`vps-init secrets` 会把标准订阅和这两条专用订阅分开显示。

Reality UUID / SubID / Short ID / X25519 密钥都是**第一次随机生成**；重跑时读取现有状态并继续使用，不会每次变更。

REALITY 的 `target` 需要额外注意：鉴权失败的连接会被 Xray 转发到 `target`。因此 V1.2.7 起自动候选不再使用 Cloudflare 共享 CDN 域名，并拒绝手动把 `cloudflare.com`、`cloudflare.net`、`workers.dev`、`pages.dev` 作为 target；旧部署若仍使用这类 target，重跑时会自动迁移到扫描出的安全候选。同时默认启用 Xray 原生 fallback 限速：首 1 MiB 后，上传 64 KiB/s、下载 128 KiB/s，并允许有限 burst。该限速只针对鉴权失败后的 fallback，不限制合法 REALITY 客户端。

## Reality Only

不需要域名。默认拓扑：

```text
VPS_IP:443   -> 3x-ui bundled Xray Reality
VPS_IP:2096  -> HTTPS Subscription
```

如果 2096 在首次部署时已经被占用，脚本会自动选择一个空闲端口并持久保存。

IP HTTPS 证书沿用 3x-ui v3.8.5 的 acme.sh short-lived 方案，80/tcp 用于 HTTP-01，但脚本直接调用 acme.sh，不再靠向 3x-ui 交互菜单连续喂回车。证书失败会停止，不降级为 HTTP；部署还会确保 `cron` 已安装并运行、安装 acme.sh cronjob，并从 root crontab 中确认 `acme.sh --cron` 真实存在，之后才报告“自动续期已启用”。

## Nginx + Reality

需要 Cloudflare 域名：

```text
Internet :443
      ↓
Nginx Stream ssl_preread
 ├─ Reality SNI -> 127.0.0.1:1443
 └─ normal TLS  -> 127.0.0.1:8443
                    ├─ lucky.<domain> -> Lucky 管理面板（/zhg）
                    ├─ xui.<domain>  -> 3x-ui
                    └─ node.<domain> -> Subscription
```

证书使用 Cloudflare DNS-01 + Certbot wildcard。Ubuntu 24.04 使用 `nginx` + `libnginx-mod-stream`；部署前会显式确认当前 Nginx 构建包含 `stream_ssl_preread` 支持，并在启动前执行 `nginx -t`。

## Lucky Web Only

用于“只做服务器，不需要代理节点”的 VPS：

```text
Base 初始化
├─ SSH / UFW / Fail2ban / BBR / Swap
├─ Docker Engine + Compose（默认）
├─ Cloudflare DNS
├─ Let's Encrypt wildcard SSL
│  ├─ <ROOT_DOMAIN>
│  └─ *.<ROOT_DOMAIN>
└─ Lucky
   ├─ 公网 HTTPS :443
   ├─ lucky.<ROOT_DOMAIN>/zhg 管理入口（默认安全入口 zhg）
   └─ 后续由用户自己添加 Docker/Web 服务反代

不会安装：
  3x-ui / Xray / Reality / Subscription / CDN WS
```

该 Profile 不需要 Nginx Stream，因为没有 Reality 与 HTTPS 争用 443；Lucky 直接监听公网 443。Cloudflare 会创建 `lucky.<ROOT_DOMAIN>` 以及 wildcard DNS 记录，证书自动同步进 Lucky。

Lucky 后台默认安全入口固定为：

```text
zhg
```

因此管理地址是：

```text
本地 / SSH 隧道：
http://127.0.0.1:16601/zhg

Lucky Web Only 公网管理：
https://lucky.<ROOT_DOMAIN>/zhg

Lucky + Reality 公网管理（Nginx Stream :443 -> Lucky :8443）：
https://lucky.<ROOT_DOMAIN>/zhg
```

脚本使用 Lucky 官方 `SetSafeURL` 写入该值，并在部署验收时读取 `BaseConfigure.SafeURL` 确认设置已真正生效。运行 `vps-init secrets`、`vps-init info` 或 `vps-init gateway` 都会显示这个安全入口和完整管理地址。

应用仍由用户自行安装。例如 Docker 端口建议只绑定 loopback：

```text
127.0.0.1:5700:5700
```

然后在 Lucky 中把 `ql.<domain>` 反代到 `http://127.0.0.1:5700`。

## Lucky + Reality

Lucky 负责 HTTPS/反代，Nginx 只作为最外层的轻量 Stream SNI 路由器：

```text
Internet :443
      ↓
Nginx Stream ssl_preread
 ├─ Reality SNI -> 127.0.0.1:1443  3x-ui bundled Xray Reality
 └─ normal TLS  -> 127.0.0.1:8443  Lucky
                    ├─ xui.<domain>  -> 3x-ui
                    └─ node.<domain> -> Subscription
```

这里不能依赖 REALITY 自己把普通 HTTPS 回落到 Lucky：REALITY 对未通过鉴权的连接会直接转发到它的 `target`，因此必须在 Xray 前面按 SNI 分流。Lucky 固定使用已校验的 `2.27.2` release；证书由 Cloudflare DNS-01 + Certbot 获取后同步进 Lucky。全新 Lucky 优先使用官方默认 `666/666` 完成首次本地登录，并立即通过 loopback API 轮换为 vps-init 持久化的管理账号；`-rResetUser` 仅作为旧安装凭据未知时的最后恢复手段。不会解析或修改加密的 `*.lkcf` 凭据字段。


### Lucky 作为默认 Web Gateway

V1.3.0 不再引入 Nginx Proxy Manager，也不再额外实现一套 vps-init 反向代理中心。职责固定为：

```text
公网 :443
   ↓
System Nginx Stream
   ├─ Reality SNI → Xray :1443
   └─ 普通 HTTPS  → Lucky :8443
                        ↓
                用户自己维护的 Web 反代
```

应用本身由用户自行安装，例如 Docker/Compose 可以完全自定义镜像、目录、环境变量和端口。推荐把应用宿主端口绑定到 loopback，例如：

```text
127.0.0.1:5700:5700
```

然后直接进入 Lucky 的 Web 服务页面，把域名反代到对应的本地端口。

Lucky 管理后台端口 `16601` 由 UFW 拦截公网访问并关闭外网登录（`AllowInternetaccess=false`），同时默认启用安全入口：

```text
127.0.0.1:16601/zhg
```

不通过 16601 直接暴露公网（公网管理统一经由 443 HTTPS 反代 `https://lucky.<ROOT_DOMAIN>/zhg`）。运行：

```bash
vps-init gateway
```

会显示可复制的 SSH 隧道命令；建立隧道后，本机浏览器访问：

```text
http://127.0.0.1:16601/zhg
```

用户名、密码以及隧道命令也会显示在：

```bash
vps-init secrets
```



## Cloudflare CDN WS 备用节点

域名 Profile 可启用 `ENABLE_CF_WS=true`。安装向导的快速模式默认开启，自定义模式可选择关闭。脚本会创建第二个 3x-ui 入站，使用 **VLESS + WebSocket**，仅监听 loopback；公网入口默认是 `edge.<ROOT_DOMAIN>`，Cloudflare DNS 会设置为橙云代理。

```text
Client
  ↓ TLS + WebSocket
edge.<domain>:443  (Cloudflare proxied)
  ↓
Cloudflare
  ↓
VPS public :443
  ↓ Nginx Stream SNI
127.0.0.1:8444  Nginx TLS
  ↓ random WS path
127.0.0.1:<random>  3x-ui bundled Xray VLESS/WS
```

Reality 节点仍使用 `node.<domain>:443` 的 DNS-only 入口，两者不会混淆：

```text
node.<domain>:443 -> Reality 直连（DNS only）
edge.<domain>:443 -> VLESS/WS/TLS via Cloudflare（橙云）
```

两个入站共用同一个 SubID。3x-ui Host 会为 CDN 入站写入公网 `TLS / SNI / Host Header / WS Path`，因此 Clash/Mihomo 的标准订阅会同时下发 Reality 和 CDN WS 两个节点。随机 WS Path 与 UUID 首次生成后持久化，幂等重跑不会无故改变。

验收会启动临时 Xray 客户端，通过 `edge.<domain>:443 -> Cloudflare -> Nginx -> VLESS/WS` 建立真实代理，并经本地 SOCKS 请求外网；不是只检查 DNS、端口或 HTTP 状态。


## Cloudflare Token

Token 不写进 `config.env`。域名 Profile 第一次部署时隐藏输入，保存到：

```text
/root/.secrets/cloudflare.ini
```

权限 `600`。建议 Token 只限制到目标 Zone，并至少具备 **Zone Read + DNS Write**。

## SSH / Netcatty 统一规范

脚本只接受 ED25519 公钥。V1.2.2 起默认采用“一把主密钥 + 每台 VPS 一个 Identity”的管理方式：

```text
Windows / Netcatty Keychain
└─ vps-main
   └─ 私钥文件：%USERPROFILE%\.ssh\vps-main-ed25519

Netcatty Identities
├─ RackNerd        -> root + vps-main
├─ DC2.LA.TRI      -> root + vps-main
├─ US.LA.TRI.Basic -> root + vps-main
└─ 新 VPS          -> root + vps-main
```

第一次没有主密钥时，在 Windows PowerShell 生成一次：

```powershell
ssh-keygen -t ed25519 -f "$env:USERPROFILE\.ssh\vps-main-ed25519" -C "vps-main"
Get-Content "$env:USERPROFILE\.ssh\vps-main-ed25519.pub" | Set-Clipboard
```

以后新 VPS **不再重新生成私钥**，始终粘贴同一个 `vps-main-ed25519.pub`。Netcatty 中把无 `.pub` 后缀的私钥导入 Keychain，Label 固定为 `vps-main`；然后每台 VPS 新建一个独立 Identity，Identity 名称建议直接使用 `SERVER_NAME`，用户名 `root`，密钥选择 `vps-main`。主机认证选择该 Identity，不再使用依赖 Windows 用户目录路径的“本地密钥”。

SSH 加固仍分两阶段：先把公钥安装到 `/root/.ssh/authorized_keys`，并启用 **root 公钥登录**，再要求保持当前会话、用第二个终端实际验证。V1.3.2 起这一步采用编号式原地循环：尚未测试、测试失败或输错选项都只停留在当前步骤，不会退出整个部署；只有明确选择“验证成功”后才关闭全局 PasswordAuthentication / KbdInteractive。最终基线是 `PermitRootLogin prohibit-password` + `PubkeyAuthentication yes`，即 root 可以用密钥直接登录，但不能用密码登录。

Ubuntu 24.04 的 `ssh.socket` 在修改端口时会执行 `daemon-reload` + 重启 socket，并用 `ss` 验证目标端口真的在监听。项目 SSH drop-in 使用 `00-00-vps-init.conf`，并验证 `sshd -T` 的实际值，避免云镜像里的 `00-hardening.conf` 等更早规则把 `PermitRootLogin` 或 `PubkeyAuthentication` 覆盖成 `no`。只要 SSH 端口和上次验证值不同，就强制重新做第二终端登录验证。

## 状态与防火墙安全

v1.3.17 起，不论 Base Only、Lucky Web Only、Reality Only、Nginx + Reality 或 Lucky + Reality，**UFW 均默认放行 TCP 22、80、443**。TCP 22 是统一 SSH 兜底端口，80 用于 HTTP/ACME 验证预留，443 用于 HTTPS/Reality。**默认不开放任何 UDP**；需要 UDP 服务时按实际端口手动配置。

自定义 SSH 端口会在 TCP 22 以外额外放行；Reality Only 的公网订阅端口（及显式 direct-ip-https 配置）按需额外放行。开放 UFW 端口并不意味着该端口一定有程序监听。

每次 apply 先确认需要的 TCP 放行，再清理**仅带 vps-init 标记**且已过时的 TCP 规则；保持未标记的人工 TCP/UDP 规则原样。绝不运行 `ufw --force reset`。已有 active UFW 的默认入站/出站策略保持不变；仅首次启用时设置默认拒绝入站、允许出站。

SSH 继续沿用两阶段公钥验证和 10 分钟自动回滚，未验证前不关闭密码登录。Reality Only 的 IP 短期证书还要求 acme.sh 自动续期任务存在且 cron active；完整验收会检查这些条件。**仍须保证 VPS 服务商的云防火墙/安全组允许公网 TCP 80**，并确保续签期间 standalone ACME 验证程序可以监听 80，否则仅配置 UFW 不足以保证续签成功。

- `DEPLOYED_PROFILE` 只会在完整 `verify` 通过后写入；单独运行 preflight 或中途失败不会占住 Profile。
- `apply` 不再执行 `ufw --force reset`；管理员的规则与已启用 UFW 的默认策略保留，旧的 vps-init TCP 规则只在必要时逐条清理。
- Reality API helper 不会把服务端 X25519 私钥写到 JSON 输出。

## 安装后的菜单

```bash
vps-init
```

```text
【安装与部署】
  1. 应用当前配置 / 首次部署（也用于修复）
  2. 继续上次失败或中断的部署
  3. 重新选择安装方案
  4. 组件管理（增装 / 修复 / 恢复）
【系统与服务】
  5. 运行核心验收
  6. 查看部署信息
  7. 查看当前状态
  8. Web Gateway / Lucky
【配置与凭据】
  9. 查看敏感凭据
 10. 修改管理账号 / 密码
 11. 编辑并校验配置（保存后按 1 应用）
【网络工具】
 12. TCPFit 调优 / TcpQuality 测速
【更新与维护】
 13. 更新 VPS Init
 14. 查看服务日志
 15. 系统完整升级（apt upgrade）
【系统重装】
 16. 一键 DD（清空系统盘，需输入 DD 确认）
  0. 退出
```

命令行也保留：

```bash
vps-init wizard
vps-init apply
vps-init verify
vps-init status
vps-init secrets
vps-init secrets --raw
vps-init passwd
vps-init passwd xui
vps-init passwd lucky
vps-init gateway
vps-init logs
vps-init update
```

其中 `vps-init secrets` 默认按中文标题分组展示当前 Profile 相关的 3x-ui / Lucky、订阅、Reality、CDN WS 和 API 信息；长链接独立换行。需要兼容脚本处理时使用 `vps-init secrets --raw` 查看原始 `KEY=VALUE`。

如果之后需要修改管理账号/密码，推荐不要直接在网页里改，而是运行 `vps-init passwd`。3x-ui / Lucky 修改成功后会同时更新实际服务、`state.env` 和 `vps-init-secrets.txt`，因此随后再次执行 `vps-init secrets` 会显示新的同步值。即使 Lucky 网页密码已被手工改过而与保存状态不一致，`vps-init passwd lucky` 也可以通过官方本机恢复流程重新对齐。

## 重要文件

配置：

```text
/opt/vps-init/config.env      600
```

状态：

```text
/var/lib/vps-init/state.env  600
```

敏感凭据：

```text
/root/vps-init-secrets.txt   600
```

验收报告：

```text
/root/vps-init-report.txt
```

Cloudflare Token：

```text
/root/.secrets/cloudflare.ini 600
```

不要把 `vps-init-secrets.txt`、Cloudflare Token、私钥上传到 GitHub 或聊天。

## 更新

```bash
vps-init update
```

会根据 `/opt/vps-init/.source.env` 返回原 GitHub 仓库更新程序文件，同时保留本机 `config.env`、state 和凭据。更新时复用本机已经安装的 bootstrap；若仓库存在正式 Release，则 payload 必须通过 `SHA256SUMS` 校验。

## 发布 Release

仓库包含 `.github/workflows/release.yml`。推送标准 tag，或创建与 `VERSION` 一致的 `release/vX.Y.Z` 分支后，GitHub Actions 会执行 self-test，生成：

```text
vps-init-X.Y.Z.tar.gz
SHA256SUMS
```

并创建 GitHub Release。打包时显式排除 `__pycache__`、`*.pyc`、`*.pyo`。Bootstrap 优先使用该 Release 和 SHA256 校验；只有 GitHub 明确确认仓库没有任何正式 Release 时才允许首次发布前回退源码 tarball。

## 当前边界

- 正式支持 Ubuntu 24.04 LTS。
- 推荐在全新 VPS 使用。
- 同一 Profile 可以幂等重跑；不自动进行任意 Profile 之间的无损迁移。
- `ENABLE_CF_WS` 已正式支持域名 Profile；`ENABLE_CF_PREFERRED`、`ENABLE_CLOUDFLARESUB` 仍为预留扩展并保持 fail-closed。
- V1.3.0 不内置 NPM 或应用安装模板；Web/Docker 应用由用户自行安装，`lucky-reality` 作为推荐的图形化 Web Gateway。
- 这是个人 VPS 实用安全基线，不是 CIS/企业合规基线。
## v1.4.0：部署恢复与维护

主菜单按安装部署、系统服务、配置凭据、网络、更新维护、系统重装分组，按显示顺序连续编号 1–16，0 退出；每行一个选项。
`vps-init resume` 使用 `/opt/vps-init/pending.env` 继续失败或中断的候选部署；
`vps-init apply` 使用已保存配置重新检查并修复。恢复会重复安全检查，复用已安装组件及原有节点身份。
最后执行阶段保存在 `/var/lib/vps-init/deployment.env`，不含密码或 Token。

`vps-init edit-config` 先编辑临时副本，校验通过再原子替换；保存不自动部署。
失败的 Profile 切换不会自动发起第二轮回滚部署：继续候选方案用 `resume`，恢复原已验证方案用 `apply`。
候选配置可能含尚未应用的管理密码，只允许 root 读取；验收提交时会移除临时密码输入和迁移授权。

结构设计与风险见 [架构审查](docs/architecture-review.md)，验证记录见 [验收报告](docs/refactor-acceptance.md)。



## 部署后的组件管理

首次安装仍使用五种推荐方案；完成部署后，在主菜单选择 **4. 组件管理**，可以增装或修复 Docker、Reality/3x-ui、Lucky、Nginx SNI 网关、Clash/Mihomo 订阅和 Cloudflare CDN WS。菜单只列出当前可用的操作：例如 base-only 可先增装 Docker、Reality 或 Lucky；CDN WS 需要已经具备域名网关和订阅。

```bash
vps-init components                     # 交互菜单
vps-init components status              # 配置状态与服务运行状态
vps-init components plan lucky          # 只预览，不执行
vps-init components add docker          # 选择官方/阿里云源，确认后增装
vps-init components repair lucky        # 修复已启用组件
vps-init components cancel              # 归档尚未开始修改系统的计划
vps-init components resume              # 使用保留的候选重试
vps-init components resume --source=aliyun  # Docker 失败后切换国内软件包源
```

自动化可以使用 `--yes`；涉及 Profile 网络布局改变还需要 `--allow-topology`。缺少域名时非交互操作会停止，不猜测域名。`--source=official` 和 `--source=aliyun` 只选择 Docker CE 软件包源，不改变 Docker Hub 镜像配置。

组件执行只运行计划中的模块，不重新执行 SSH 加固、Swap 或系统升级。`PROFILE` 继续表示当前有效网络布局；`INITIAL_PROFILE` 状态记录首次方案。旧配置、未知配置字段和已有节点身份继续复用；Reality 从独占 443 扩展到网关时，通过 `REALITY_PUBLIC_ADDRESS` 保留已发布的 IP 节点地址，并保留原有 IP 订阅地址。

网关变化可能短暂中断连接，交互模式需要输入 `CHANGE` 再确认。程序检查外部服务和端口冲突，不提供自动接管、卸载或任意网关替换。

组件失败候选、步骤进度和备份位于 `/var/lib/vps-init/component-operation/`，成功后归档至 `component-history/`；目录仅 root 可访问。恢复重跑同一计划的幂等步骤，复用已有安装与节点，不要求重新填表。完整部署与组件操作共用锁，存在未完成组件操作时不能开始完整部署或编辑正式配置。

备份中的 `services.tar.gz` 是相关服务文件快照，3x-ui 数据库单独使用 SQLite backup API 保存为 `backup/x-ui.db`，包含已提交 WAL 数据。**备份用于人工恢复，不等于自动事务回滚**：软件包安装、DNS 和签发的证书不自动撤销；恢复数据库前需停止服务并处理旧 WAL/SHM 文件。外部手工编辑正式配置会使恢复停止，须先人工核对候选和原配置。

本功能的自动测试隔离模拟系统操作；真实 VPS 的 DNS、证书签发、SNI 切换、旧客户端继续连接和冷启动仍需验收。暂不包含第三方应用服务。

停用不等于卸载：组件管理会使用项目保存的 3x-ui/Lucky 身份和 Nginx 管理标记识别以前安装的组件。仅有软件文件、没有项目归属记录的安装仍会被拒绝接管。尚未产生 `mutations-started` 的失败计划可用 `components cancel` 归档；已开始执行的计划只能恢复，取消不是回滚。Docker repair 会执行软件包安装，可能升级已安装的 Docker/Compose。
