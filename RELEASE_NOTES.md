# Release Notes

## v1.5.2

- 修复一键 DD（`vps-init reinstall`）仅固定 `reinstall.sh` 提交而未固定脚本内 `confhome`/`confhome_cn` 的问题，消除上游 `main/trans.sh` 推进时必现的 `This script is outdated` 报错并补齐固定提交完整性。
- 修复 `verify` 阶段对新建 Cloudflare CDN WS 橙云记录缺少传播重试导致的首次部署瞬时误失败；为 `verify_cf_ws_dns_is_proxied`、公网 HTTPS 前端和 CDN WS 端到端握手增加可配置有界重试，同时改用动态本地 SOCKS 端口避免与容器端口冲突。
- 优化 `core/network.sh`：配置 `net.core.default_qdisc=fq` 后立即通过 `tc qdisc replace` 切换默认网卡活动 qdisc 为 `fq`（无需重启生效），并在验收报告输出实际 `Active qdisc`。
- 加强 `modules/cloudflare/cloudflare.py verify`：在验证 Zone Read 的同时检查 DNS 记录读取权限，并提供更清晰的排障错误提示。
- 优化 `vps-init info` / `status` 输出以展示 Cloudflare CDN WS 路由与入口域名，并修复 `state.env` 尚空时 `vps-init info` 触发 `XUI_WEB_BASE_PATH` 未绑定变量错误；`vps-init upgrade-system` 支持 `--yes`/`-y` 非交互参数；基础依赖补齐 `iputils-ping`；`install.sh` 解压时归一化属主（`--no-same-owner`）；澄清 Lucky 16601 端口防护说明。
- 新增 `verify/tests/test_field_optimizations.py` 回归测试并完成 Ubuntu 24.04 实机复验。

## v1.5.1

- 修复停用后的项目 3x-ui/Lucky/Nginx 被误判为外部安装，允许根据历史归属记录重新启用。
- 完整 apply 迁移到 lucky-reality 时，先释放项目 Lucky 占用的 443，再执行预检和后续配置。
- 增加 components cancel：仅归档尚未开始变更的计划，解除部署阻塞；已开始的操作仍须 resume。
- 新增实机反馈回归测试；未操作真实 VPS，修复仍需按原实机路径复验。

## v1.5.0

- 增加部署后组件管理：状态、计划、增装、修复及独立恢复；保留五种 Profile 和已有配置。
- 增量执行按依赖选择模块；支持 Docker 官方/阿里云源及恢复切源，网关布局改变需要明确确认。
- 共用部署锁、提交前配置冲突检查、逐监听端口归属检查、root-only 备份和 SQLite 一致性备份。
- 网关扩展保留原 Reality 公网地址和 IP 订阅，相关代理与验收同步适配。
- 暂不包含第三方应用、卸载及自动回滚；真实 VPS 拓扑迁移仍需验收。

## v1.4.2

- 主菜单按显示顺序连续编号 1–15，0 退出，每行一个选项；同步调整命令分发和文档。
- 新增 PTY 测试，逐项验证全部 15 个菜单入口、编号顺序和无效输入；保留操作失败返回菜单测试。
- 菜单快捷编号发生变化，请按新版屏幕提示操作；CLI 子命令、持久化配置和部署参数保持兼容。
- DD 等系统操作使用模拟入口测试，不执行真实 VPS 变更。

## v1.4.1

- 修复 Reality 扫描菜单和非交互默认选择可能推荐项目自身拒绝的 Cloudflare 目标；扫描与自动选择统一过滤高风险、私网、不可用或字段不全的结果，无安全候选时提前失败。
- 明确 REALITY_CANDIDATES 是上游扫描请求提示，不保证限制上游返回的内置清单。
- 修复系统升级成功但没有 reboot-required 标志时错误返回 1；成功返回 0，需要重启时仍保留警告。
- 修复自测依赖宿主机真实 systemd 文件的问题，使用隔离的服务归属测试数据。
- 新增 4 组实测反馈回归测试。未修改线上 VPS、DNS、Docker 源及 TcpQuality/Lucky 的未确认行为；修复尚需线上复验。

## v1.4.0

- 分离 CLI、菜单、部署编排、配置、状态及信息展示，保留五种 Profile 与既有组件路径。
- 新增 `vps-init resume`：失败或中断后保留 root-only 候选配置；`apply` 用当前配置修复。阶段记录独立保存，部署互斥避免同时执行。
- 新增 `vps-init edit-config`：编辑临时副本，校验通过后原子替换；保留高级配置，成功提交后移除临时密码输入与迁移授权。
- 主菜单按安装部署、系统服务、配置凭据、网络、维护和重装分组；操作失败返回菜单，输入错误可重试，EOF/取消不再默认确认。
- 修复条件调用抑制 Bash errexit、DD 下载失败继续执行、取消返回码丢失、UFW pipefail 误判及非项目服务误停问题。
- 更新前验证完整程序入口，保留配置及恢复候选，备份/切换失败保护原安装；Lucky 下载增加超时，Docker 保留官方/阿里云源并提供恢复提示。
- 新增 17 项工作流与 3 项 bootstrap 测试，保留原有 SSH、防火墙、Docker、Lucky、3x-ui 测试；Linux CI 和密钥扫描通过。
- 验证边界：真实 Ubuntu 24.04 VPS 全栈安装、SSH 双终端、ACME 续期和节点联通尚需实机验收；本版本不宣称已完成真机测试。

## v1.3.22

- 系统初始化阶段默认安装 `nano`、`vim-tiny`、`git`、`less` 等日常管理基础工具，避免 Ubuntu Minimal 缺少编辑器。
- 主菜单编辑配置时尊重有效的 `EDITOR`，否则自动使用 `nano` / `vi` / `vim`；均不存在时自动补装 `nano`。
- 明确区分菜单中的“应用当前配置 / 首次部署”“手动编辑配置”和“重新选择安装方案”，减少混淆。
- 增加基础软件和编辑器回退检查。

## v1.3.21

- 精简安装向导：快速/自定义模式共用简明部署方案菜单，取消重复的节点安装与 Web Gateway 选择。
- 自定义模式仅在相关方案下询问 Cloudflare CDN WS，并单独提供 Docker 选项；高级 SSH、Reality Target、面板/订阅路径设置改为按需展开，默认沿用安全的现有 SSH 端口和常用路径。
- 重整最终部署摘要，按方案、基础配置、节点/Web 服务和可选组件分组显示；增加五种部署方案映射回归测试。

## v1.3.20

- 3x-ui 默认将 Freedom Protocol Strategy 设置为 `UseIPv4v6`，通过 Xray Settings API 保存并验收；同时设置面板兼容字段与当前 Xray 的 `streamSettings.sockopt.domainStrategy`。
- 自定义安装改为组件级选择：是否安装 3x-ui + Reality、是否安装 Lucky、选择 Nginx HTTPS 入口、是否启用 Cloudflare CDN WS、是否安装 Docker；对 WS / 443 复用所需的 Nginx 依赖自动适配。
- 保留快速安装的原有预设 Profile；新增组件组合映射和 Xray 模板更新的回归测试。

## v1.3.19

- 修复 `lucky-reality` 默认未创建 `lucky.<根域名>` DNS 记录、未配置 Lucky 管理面板反代的问题。
- Lucky 管理入口现在通过既有公网 TCP 443 / Nginx Stream / Lucky HTTPS 后端访问，默认地址为 `https://lucky.<根域名>/zhg`；DNS 记录保持 Cloudflare DNS only，不要求橙云 CDN。
- `vps-init secrets`、`info`、`gateway` 显示 Lucky 公网管理地址；验收新增 Lucky 管理域名 HTTPS 端到端检查及回归测试。

## v1.3.18

- 修复一键 DD 检测到现有 root ED25519 公钥时仍同时传入 `--password` 的错误。上游重装脚本禁止密码和 SSH 公钥同时指定；现在有公钥时仅传入公钥，无公钥时才提示设置临时密码。
- 增加回归测试，确保公钥路径不传入密码参数，防止一键 DD 在重启清盘前失败。

## v1.3.17

- 所有 Profile 的 UFW 统一默认放行 TCP 22、80、443；UDP 不自动开放，需管理员按具体服务需求手动允许。
- 自定义 SSH 端口在 TCP 22 之外额外放行；直连 IP HTTPS 订阅端口仍按 Profile/配置按需开放。
- 调整防锁死顺序：先确保需要的 TCP 端口放行，再逐条删除过期的 vps-init TCP 规则；不重置已有 UFW 规则、不删除手动规则。
- 已启用的 UFW 保留现有默认策略；首次启用时先放行 SSH/80/443，再设置 deny incoming / allow outgoing 并启用。
- 验收新增三个 TCP 基础端口、附加 SSH 端口检查；Reality Only 额外确认 IP 短期证书自动续签 cron 正在运行并已设置。
- 新增纯模拟 UFW 行为测试，覆盖所有五种 Profile、首次安装、重跑幂等、旧项目规则清理及人工 TCP/UDP 规则保留。

## v1.3.16

- 新增“网络调优 / TCP 测速”工具入口，不自动改变任何现有 Profile；仅在用户主动运行时执行。
- 集成 TCPFit v0.5.9，固定到上游 commit `38fbf5af30daf87735f2ffbc5e0905033ee2b86e`，入口脚本按上游 SHA256 校验；VPS Init 默认关闭 TCPFit 匿名运行计数。
- 新增 `vps-init tcpfit`，支持直接进入 TCPFit 菜单，也可透传 `status`、`rollback` 等上游子命令。
- 集成 TcpQuality，固定到上游 commit `1b58a192c881e9eb500910997f14fde7c2c607ef`；默认 `vps-init tcpquality` 只跑 IPv4 北京/上海/广东三地三网单线程测速，不跑 IPv6、不上传排名。
- `vps-init tcpquality full` 提供 IPv4 丢包探测 + 三网测速，`route` 提供 IPv4 三网回程识别，`gd` 保留仅广东测速，`raw` 可显式透传上游参数。

## v1.3.15

- 安全收口：移除仓库中的真机验收报告，避免公开真实 VPS IP、域名、SSH 用户/端口、服务端口拓扑等基础设施信息。
- 扩大本地敏感文件忽略规则，覆盖常见 .env、密钥、证书和私密目录，降低误提交风险。
- Release 打包明确排除内部 docs 与常见敏感文件，并增加打包后敏感路径检查。
- 新增 Gitleaks CI，对 push / pull request 自动扫描 Token、私钥、密码等高风险凭据。

## v1.3.14

- SSH 回滚任务持久化当前事务标识；中断后重跑会使旧任务失效，并保留首次修改前的配置供新任务恢复。回滚与最终配置提交共用文件锁，避免旧任务覆盖已验证成功的端口和认证策略。
- IP 证书 SAN 改为解析完整地址并精确比较（兼容 Ubuntu OpenSSL 的退出码行为），拒绝把 `203.0.113.100` 的证书当作 `203.0.113.10` 的证书复用。
- 新增回归测试，覆盖中断重跑、旧任务执行、失败重试、提交/回滚竞争及相似 IP 地址。

## v1.3.13

- 修复真机封版验收中发现的 apt/dpkg 锁竞争：`unattended-upgrades` 可能在普通 `apply` 的后续 Docker 安装阶段抢到锁，导致 `apt-get install docker-ce` 偶发退出 100。
- 新增统一的 `apt_get_with_lock_retry`：正常情况下先等待已有 apt/dpkg 锁；若在“检查锁”和真正执行 `apt-get` 之间发生竞态，只对明确的 lock error 自动等待并重试。
- 锁检查补充 `/var/cache/apt/archives/lock`，覆盖 package archive 阶段。
- Docker、Certbot、Nginx、订阅依赖、基础系统和 preflight 中的 apt 操作统一走锁安全 helper；bootstrap 安装器保持独立，不扩大启动阶段改动。
- 非锁类 `apt-get` exit 100 不会被盲目重试，仍立即返回真实错误。
- 新增行为测试：第一次模拟 dpkg lock 返回 100、第二次自动成功；普通包错误只执行一次；同时验证 archives lock 已纳入等待范围。

## v1.3.12

- 修复 SSH Stage 1 在 Ubuntu 24.04 / OpenSSH 9.6 上立刻失败：配置写入的是 `PermitRootLogin prohibit-password`，但 `sshd -T` 实际输出 `without-password`。旧校验按字面量比较，Stage 1 在进入第二终端确认前就退出，10 分钟回滚任务却已经挂上。现在把这两个 key-only 别名视为同一策略。

## v1.3.11

- 修复 SSH Stage 1 自动回滚 timer 的 systemd unit 名称：之前尾部误写成字面量 `$`，首次走 SSH 二次验证时可能导致 `systemd-run --unit` 拒绝该名称并中止部署；现在使用真实 shell PID 生成合法且唯一的 unit 名。
- 修复自动回滚已经触发后重新进入 Stage 1 时的旧 marker 残留：每次重新 arm rollback 都先清除旧的 `fired` 标记，避免用户完成第二次密钥验证后仍被反复判定为“回滚已经执行”。
- 行为测试新增 rollback unit 名称格式校验和 marker re-arm 清理验证，防止这两个首次部署路径问题再次回归。

## v1.3.10

- 修复重复部署重启 `ssh.socket` 打满 systemd 启动次数限制的问题。目标端口已经在监听时只重载 sshd（SIGHUP），不再重启套接字。端口未监听时才 `daemon-reload`，并先 `reset-failed` 再重启套接字。

## v1.3.9

- 修复已经开过安全入口的 Lucky 重跑：`/version` 和 `/api/login` 都会挪到 `/zhg` 下面，根路径返回 404。启动等待和后续 API 调用会自动改用安全入口，避免第二次部署在“Lucky 后台未启动”处退出。

## v1.3.8

- 修复 Lucky Web Only 验收：安全入口生效后，Lucky 把 `/version` 挪到 `/zhg/version`，根路径会返回 404。验收和后续改密等待改为请求安全入口下的版本接口，避免一次成功的部署被这一项打回。

## v1.3.7

- 修复 Lucky 证书重跑：已有 `vps-init-wildcard` 备注时不再重复上传同名证书。Lucky 会拒绝重复备注（`CertificateRemarkNameConflict`），v1.3.6 因此在第二次部署或切到 Lucky Web Only 时退出。
- 证书内容相同则直接复用。证书内容变化时，先用新的备注上传并确认新证书存在，再删除旧的项目管理证书；上传失败不会删除旧证书。

## v1.3.6

- 稳定性优先版本：修复代码审查发现的重跑、失败恢复和已有配置保护问题，本版本不新增应用功能。
- SSH 真正改为两阶段：Stage 1 保留部署前有效的 PasswordAuthentication / KbdInteractiveAuthentication，只额外启用 root 公钥；第二终端确认密钥登录成功后才切换为 key-only。
- SSH Stage 1 增加 10 分钟 systemd 自动回滚保护；若当前会话意外断开或验证未完成，会恢复修改前的 vps-init SSH drop-in。验证成功后自动取消回滚任务。
- Lucky 反代重跑不再丢用户配置：保留用户自行添加的 ProxyList、Basic Auth、WAF 和其他可调字段，只替换 vps-init 自己负责的 lucky-admin / 3x-ui-panel / subscription 子规则；写入失败时尝试恢复原规则。
- Docker daemon.json 改为 JSON 合并：保留 data-root、registry-mirrors、网络、runtime 等已有字段；用户选择非 json-file 日志驱动时不强行覆盖。写入前执行 dockerd --validate，Docker 重启失败会尝试恢复原配置。
- 项目版本变量改为 VPSINIT_VERSION，避免 /etc/os-release 的 VERSION 污染部署版本记录。
- Cloudflare Token 不再因一次验证失败删除旧凭据。网络超时、429、5xx 会保留旧 Token 并停止；新 Token 只有验证成功后才原子替换旧文件。
- Lucky 证书同步改为“先校验证书/私钥匹配 -> 上传并确认新证书 -> 再删除旧证书”，避免新文件异常时先删掉可用证书。
- Reality Only 的 IP 证书复用增加 SAN 当前 IP 与证书/私钥匹配检查；VPS 换 IP 后不会继续复用旧 IP 证书。
- 普通 vps-init apply 不再执行 apt-get -y upgrade；仅确保依赖包可用。完整系统升级拆为 vps-init upgrade-system 和主菜单独立操作。
- 新增行为测试：连续 Lucky 配置保留用户反代、Lucky 更新失败恢复原规则、Docker 配置合并、Cloudflare API 故障保留旧 Token、IP SAN/密钥匹配、SSH Stage 1 认证策略保留、普通 apply 不执行 full upgrade。

## v1.3.5

- Lucky Profile 默认设置后台“安全入口”为 `zhg`，使用 Lucky 官方 `SetSafeURL` 配置项；部署完成后会读取 `BaseConfigure.SafeURL` 再次校验。
- Lucky 本地管理地址改为 `http://127.0.0.1:16601/zhg`；Lucky Web Only 的公网管理地址改为 `https://lucky.<ROOT_DOMAIN>/zhg`。
- `vps-init secrets` 新增“安全入口”字段，并显示带安全入口的完整本地/公网管理地址。
- `vps-init info`、`vps-init status` 和 `vps-init gateway` 同步显示 Lucky 安全入口及完整管理 URL。
- 验收新增 Lucky SafeURL 配置检查，并在 Lucky Web Only 中实际请求安全入口路径。

## v1.3.4

- 修复全新安装 Lucky 时凭据初始化失败：新安装先尝试 Lucky 官方默认账号 `666/666`，成功后立即通过本地 API 轮换为部署向导中设置的用户名/密码。
- 不再把 `-rResetUser` 当作全新安装的常规路径；官方运行时重置仅作为“已有 Lucky 且当前凭据未知”的最后恢复手段。
- 运行时重置增加短暂重试和更明确的错误提示；即使恢复通道不可用，也明确提示无需 DD / 重装系统，只需修复 Lucky 后重跑部署。
- 保留最终凭据验证：轮换后必须用项目管理账号成功调用 Lucky API 才继续证书同步和 Web Gateway 配置。

## v1.3.3

- Cloudflare Token 输入步骤现在直接显示可点击/复制的 API Token 创建地址：`https://dash.cloudflare.com/profile/api-tokens`。
- 同屏提示使用 `Edit zone DNS` 模板，并把 Zone Resources 限定到当前根域名。
- 明确列出脚本需要的权限：`Zone / Zone / Read` 与 `Zone / DNS / Edit`，减少来回查找和权限配错。

## v1.3.2

- SSH 第二终端验证改为原地循环，不再使用容易误操作的单次 `[y/N]`；未测试、测试失败或输错选项都不会退出整个部署。
- SSH 验证界面改为编号选择：1=已验证成功并继续切换 key-only；2=继续等待测试；3=重新显示测试说明；只有用户主动 Ctrl+C 才中止。
- 保持安全边界不变：在明确确认第二个 SSH 会话可以使用 ED25519 密钥登录前，项目不会关闭全局 PasswordAuthentication / KbdInteractiveAuthentication。
- 其余可恢复输入（菜单、域名格式、面板密码二次确认、Cloudflare Token）继续保持原地重试，不要求重新填写前面的部署参数。

## v1.3.1

- 修复一键 DD 交互：正常 `vps-init wizard` 不再先询问是否重装，DD 改为独立 `vps-init reinstall` 和主菜单入口；DD 完重新进系统后直接看到安装方式 / Profile。
- DD 密码改为隐藏输入；即使上游 `bin456789/reinstall` 输出摘要，也会在 vps-init 层统一把 Password/密码字段脱敏为 `[hidden]`。请求 reboot 不再使用特殊非零返回码触发全局 ERR trap。
- SSH 公钥向导明确显示 VPS 端公钥位置 `/root/.ssh/authorized_keys`；首次创建主密钥时同时显示 Windows 公钥文件位置。
- 保留并明确显示 `Base Only`，新增 `Lucky Web Only` Profile：Base + Docker Engine/Compose + Lucky + Cloudflare DNS + wildcard SSL，不安装 3x-ui、Xray、Reality、订阅或 CDN 节点。
- `Lucky Web Only` 中 Lucky 直接监听公网 443，不安装 Nginx Stream；自动创建 `lucky.<ROOT_DOMAIN>` 和 wildcard DNS，申请 `ROOT_DOMAIN + *.ROOT_DOMAIN` 证书并同步到 Lucky。
- `Lucky Web Only` 默认安装 Docker，Lucky 管理用户名/密码支持向导自定义；`vps-init info`、`gateway`、`secrets` 和完整 verify 均识别该 Profile。
- 新增验收：Docker active、Lucky active、443 由 Lucky 持有、wildcard 证书有效、本地 Lucky API 可用、`https://lucky.<domain>` 可通过本机 443/SNI 正常访问，并确认 3x-ui/Nginx 未误启动。

## v1.3.0

- 明确 Web Gateway 分工：不引入 Nginx Proxy Manager，也不新增 vps-init 自己的反向代理中心；系统 Nginx 仅负责公网 443 / SNI Stream 基础入口，应用反向代理默认交给 Lucky 图形界面维护。
- 安装向导将 `Lucky + Reality` 标记为推荐的域名方案，并说明其用途是“图形化 Web Gateway + Reality，共用公网 443”；`Nginx + Reality` 保留为轻量/高级、配置文件管理方案。
- 新增 `vps-init gateway` 和主菜单 “Web Gateway / Lucky”，可快速查看当前 Gateway、服务状态、Lucky 本地管理地址以及推荐的访问方式。
- Lucky 管理后台继续只监听 `127.0.0.1:16601`，不直接暴露公网；部署时生成可复制的 SSH 隧道命令并写入 root-only secrets。
- `vps-init secrets` 的 Lucky 分组新增 SSH 隧道命令；连接隧道后在本机打开 `http://127.0.0.1:16601` 即可管理反向代理。
- 修正 `lucky-reality` 的部署信息/日志展示：明确系统 Nginx Stream 仍是外层 443 入口，Reality 走 `127.0.0.1:1443`，普通 HTTPS 走 Lucky `127.0.0.1:8443`。
- v1.3.0 不包含应用安装模板。Docker/Compose/应用由用户自行安装和自定义，之后直接在 Lucky Web 服务中配置反向代理。

## v1.2.8

- 新增 `vps-init passwd` 凭据管理入口，可交互修改 / 重置 3x-ui 与 Lucky 的管理用户名和密码。
- 3x-ui 修改完成后会立即重启并验证本地 API，同时把新用户名、密码和 API Token 同步写入 root-only state / secrets。
- Lucky 优先使用当前已保存凭据修改；如果用户曾在网页里手工改过导致保存凭据失效，会使用 Lucky 官方本机恢复命令重置管理入口，再写入用户新设置的凭据。
- 主菜单新增“修改管理账号 / 密码”。也支持 `vps-init passwd xui` 和 `vps-init passwd lucky` 直接进入指定面板。
- 密码输入不回显，至少 8 个字符并要求二次确认；修改后再运行 `vps-init secrets` 会显示同步后的新密码。

## v1.2.7

- REALITY 安全加固：不再把 Cloudflare 共享 CDN 域名作为自动/手动 target；旧版本若已经使用此类高风险 target，重跑时会自动迁移到扫描出的安全候选。
- 为 REALITY 鉴权失败后的 fallback 流量加入 Xray 原生限速：默认 1 MiB 后开始限速，上传 64 KiB/s、下载 128 KiB/s，并保留有限 burst；合法 REALITY 客户端不受影响。
- 新增独立的 Clash/Mihomo 订阅地址并写入 root-only secrets，同时保留标准订阅 URL 和 /mihomo/ 明确端点；验收会真实请求独立 Clash 路径并确认返回 YAML。
- 安装向导新增 3x-ui 管理用户名/密码输入；Lucky Profile 同时新增 Lucky 用户名/密码输入。密码输入不回显、不写入普通 config.env；留空时保持现有凭据，新部署则自动随机生成。
- `vps-init secrets` 改为中文分组输出，按当前 Profile 展示 3x-ui、Lucky、订阅、Reality、CDN WS 和 API 信息；长链接单独换行。原始 KEY=VALUE 输出保留为 `vps-init secrets --raw`。
- 默认 Reality 候选改为 `dl.google.com,www.apple.com,www.google.com,github.io`，并新增 fallback 安全参数校验和验收。

## v1.2.6

- 新增真正可用的 Cloudflare CDN 备用节点：3x-ui 自动创建独立的 `VLESS + WebSocket` loopback 入站，`edge.<domain>` 自动写入 Cloudflare 橙云 DNS，公网仍复用 443。
- Nginx Stream 的 SNI 分流新增可扩展映射：Reality 继续走 `127.0.0.1:1443`，普通面板/订阅继续走 `8443`，CDN SNI 单独进入 `127.0.0.1:8444`，再按随机 WS Path 转发到 3x-ui 自带 Xray。
- 3x-ui Host 自动为 CDN 入站登记 `TLS + SNI + Host Header + WS Path` 公网参数，并与 Reality 共用同一个 SubID；Clash/Mihomo 标准订阅会同时下发 Reality 和 CDN WS 两个节点。
- CDN 验收不是只测 HTTP：会启动临时 Xray 客户端，经 `edge.<domain>:443 -> Cloudflare -> Nginx -> VLESS/WS` 建立真实代理，再通过 SOCKS 请求 Google 204；同时检查橙云 DNS、订阅参数、loopback listener 和 Nginx 8444。
- 域名 Profile 的快速安装默认启用 CDN WS 备用节点；自定义安装可显式关闭。手工配置仍通过 `ENABLE_CF_WS=true/false` 控制。
- 保留 `edge.<domain>/zhg/` 面板代理与 `/sub/` 订阅别名，避免新增 CDN 节点后破坏此前的 Cloudflare 安全访问入口。

## v1.2.5

- 在真实 Ubuntu 24.04 RackNerd VPS 上完成四种 Profile 的完整回归：`base-only`、`reality-only`、`nginx-reality`、`lucky-reality` 均通过部署与验收，并覆盖幂等重跑；域名方案还完成了冷启动后的再次验收。
- Reality 验收升级为真实端到端握手，并验证公网订阅、Mihomo/Clash YAML、订阅中公布的公网 Reality 端点以及公网 3x-ui 面板。
- Reality 入站支持受控 Profile 迁移，并通过 3x-ui Host 显式登记真实公网端点，避免订阅泄露 loopback/内部监听地址。
- Cloudflare Token 录入改为先验证 Zone 再落盘，支持账号级 Token，输入失败可重试，不会保存未验证凭据。
- 向导和 Profile 切换改为事务式：配置只在完整验收成功后持久化；失败迁移会自动回滚并能识别/清理上次失败留下的拓扑残留。
- 修复多处 `set -o pipefail` 下的 SSH/预检误判，并改进 DD 重启交接、向导返回路径和部署信息展示。
- Lucky 2.27.2 不再按旧版明文配置处理管理员信息；使用官方运行时重置命令恢复本机管理入口，再通过 loopback API 立即轮换为项目随机凭据，并适配当前 nonce/token、证书和 WebService API。
- 修正 `lucky-reality` 的 443 拓扑：不能依赖 REALITY 自身把普通 HTTPS fallback 到 Lucky；现统一使用 Nginx Stream `ssl_preread` 做最外层 SNI 分流，Reality 监听 `127.0.0.1:1443`，Lucky HTTPS 监听 `127.0.0.1:8443`。

## v1.2.4

- 一键 DD 固定向 `bin456789/reinstall` 传入 `--user root`，避免无交互执行时停在 Username 提示并因 EOF 退出。
- Lucky 不再假定 `666/666`。启动后从 root-only 的 `/opt/lucky/lucky.conf` 读取实际当前管理员凭据，通过 loopback API 认证后立即轮换/对齐到 vps-init 持久化的随机凭据。
- Lucky 管理凭据接管逻辑保持幂等：若项目凭据已经可登录则不改；否则才使用本地配置中的当前凭据完成一次安全接管。
- 新增相应 self-test，防止 DD 用户名交互和 Lucky 默认口令假设回归。

## v1.2.3

- Bootstrap 的 Release 探测改为 fail-closed：只有 GitHub 明确返回“没有正式 Release”时才允许首次发布前源码回退；网络/HTTP/重定向异常不再被误判为“无 Release”。
- 一键 DD 会保留 root 的全部唯一 ED25519 公钥，并把 `vps-main` 优先传给固定版本的 `bin456789/reinstall`。
- Reality Only 的 short-lived IP 证书续期从 best-effort 改为强校验：确保 `cron` active、`acme.sh --install-cronjob` 成功，并确认 root crontab 中存在 `acme.sh --cron`。
- Release 打包与持久化复制排除 `__pycache__`、`*.pyc`、`*.pyo`。
- 3x-ui v3.8.5 的安装器/仓库脚本固定到 commit `7ef22f94c950ff09f0870e2295fa65ad5968742c`，release archive 同时使用项目内置 SHA256 再校验一次。
- 增加对应 self-test 回归检查，防止这些部署安全路径以后退化。

## v1.2.2

- SSH 管理统一为一把 `vps-main`：Windows 私钥固定建议为 `vps-main-ed25519`，所有普通 VPS 复用同一个公钥。
- Netcatty 统一为“每台 VPS 一个 Identity”：Identity 名称使用 VPS 名称，Username=`root`，Key=`vps-main`；Host 绑定 Identity，不再依赖“本地密钥”路径。
- SSH 向导不再默认按服务商/IP为每台 VPS 生成不同私钥；只有第一次才提示生成 `vps-main`。
- Stage 1 会明确启用 root 公钥登录，再要求第二终端验证；最终保持 `PermitRootLogin prohibit-password` + `PubkeyAuthentication yes`。
- 项目 SSH drop-in 提前为 `00-00-vps-init.conf`，并验证 `sshd -T` 实际值，避免 `00-hardening.conf` 等云镜像规则把 root/public-key 登录覆盖为 `no`。
- 部署后直接打印 Netcatty Keychain / Identity 配置提示。

## v1.2.0

- 中文向导第一步新增“一键 DD / 重装 Ubuntu 24.04 Minimal”。
- 使用此前采用的 `bin456789/reinstall`，固定到当前审阅提交 `2bcbc96100fe733bf9a16d609f799246f62666e5`。
- DD 前要求输入大写 `DD` 二次确认；OpenVZ/LXC 自动拒绝。
- 如当前 root 已有 ED25519 authorized key，重装时自动带入并保持当前 SSH 端口。
- 上游重装准备完成后可在 reboot 前执行 `bash /root/reinstall.sh reset` 取消。
- DD 完成后重新运行同一条 VPS Init 命令即可继续。

## v1.1.0

- 新增 GitHub 风格的一键 `install.sh` Bootstrap。
- Bootstrap 优先下载最新 GitHub Release + `SHA256SUMS`，失败才回退源码 tarball。
- 安装后提供全局 `vps-init` 命令。
- 新增中文交互向导：快速安装 / 自定义安装。
- 新增交互管理菜单：部署、验收、状态、凭据、配置、更新、日志。
- Fresh install 的 3x-ui Panel URI 默认固定为 `/zhg/`。
- Panel URI 与 Subscription URI 为独立设置，V1.1 默认都为 `/zhg/`；SubID 仍首次随机生成并保持。
- Clash/Mihomo 默认开启：Subscription、Routing、Auto Detect，UA `(?i)(clash|mihomo)`；JSON Subscription 默认关闭。
- 独立 Clash endpoint 保持 `/clash/`，避免与标准订阅路径发生路由冲突；Mihomo 仍可用标准订阅 URL 的 UA 自动识别获得 YAML。
- 订阅端口首次冲突时自动选择空闲端口并持久化。
- SSH 向导可复用已有 ED25519 authorized key，并能打印 Windows PowerShell 生成命令。
- 新增 `.github/workflows/release.yml`，tag 自动 self-test、打包并发布 Release。
- 保留 v1.0 的四种 Profile、幂等 state、root-only secrets 和安全边界。
