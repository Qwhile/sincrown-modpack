# 罪冕：蚀天 · SinCrown: Eclipse Pack v1

[下载整合包 v1](https://github.com/yemingchenxin/sincrown-modpack/releases/tag/v1) · 整合包以 `v1` 标记首版，内置罪冕模组和导出文件沿用 `0.4.0`。HMCL 联机双方都导入 `.mrpack`，只有独立开服才用 `-server.zip`。GitHub 自动生成的 Source code 不是启动器安装包。

Minecraft **1.21.1** · NeoForge **21.1.268** · 64 位 **Java 21**。一至四人，三域任选顺序。世界堕落位阶决定主线；任务书记录经历，不要求先做支线。建议先用新世界，客户端起步分配 6–8 GiB 堆内存。

## 直接开始

1. 在 Prism Launcher 创建实例 → 导入；Modrinth App 创建实例 → 从文件导入；PCL2 / HMCL 使用支持 Modrinth 格式的版本，将 `dist/SinCrown-Eclipse-Pack-0.4.0.mrpack` 拖入或选择导入整合包。选择 Java 21。启动器会联网取索引里的 51 个 JAR。FTB 三件套与罪冕已置于覆盖层。如果启动器不识别 `.mrpack`，手动新建 1.21.1 / NeoForge 21.1.268 隔离实例，退出后将本工程**已拉取完成**的 `overrides/` 内四个目录直接复制到游戏目录，不要多套一层 `overrides`。
2. **客户端和服务端都已包含暮色森林 4.8.3345。** HMCL 联机时房主与朋友分别导入同一份新版 `.mrpack`，无需额外放入 JAR。旧包与新版同名，请新建隔离实例以免混用。世界达到位阶 II 后可进入暮色森林。
3. 初始配置关闭可选 Sound Physics 下载，保留三域原始立体声。若要装目标版本下的测试版，见下方开关。选项 → 按键中优先保留罪冕键位，重绑地图、配方查询和法术轮盘中冲突的键。
4. 进入生存世界，核对《罪冕启示录》与 FTB 任务书各一本、四份鸡蛋三明治。启示录由主模组发放，其他物资按世界和 UUID 记一次。FTB 任务书在 `config/ftbquests/quests/lang/zh_cn.snbt`，非中文客户端也回退到中文。手动勾选是实践清单；击杀、世界里程碑和三罪共鸣以实际进度判定。

## 四幕路标

|位阶|此时去做什么|
|---|---|
|I · 灰烬|在启示录打开投影，祭坛核心四向各隔一格放仪式台。右击选途，K 学觉醒。任一域三塔取祭品，持三枚入圣殿，击败首位魔君。|
|II · 初蚀|暮色森林入境解除限制，林中仍需按自身顺序推进。挑战另一座罪域，收集第二枚印记；秘法、农田和工坊均可选。|
|III · 双冕|两域通关。尝试六秒三罪接力；单人装备另两途印记再以技能凑齐。满 1100 且已通对应域、学终极技后尝试跨系。祭坛四台各一紫水晶碎片可变轨，K 切页悬停按键绑定。|
|IV · 蚀天|三罪全通后按讨伐录击败灾变八王。召唤物/祭坛/灾厄之眼由三罪全通或当前 IV 解封；不会清除地图中自然生成的敌人。|

**K** 技能树 · **O** 实时数值栏 · **J** 主线指引 · **R/V/Z/B** 三招与终极技 · **G** 圣遗物/副罪槽 · **H** 贪婪预算。罪域内手持钥匙潜行右键，每五秒寻路一次；集齐三份祭物后改寻圣殿。详细数值见 [BALANCING.md](BALANCING.md)。

## 联机与开服

1. 在独立空目录，用 Java 21 执行 `java -jar neoforge-21.1.268-installer.jar --installServer`，安装器从 NeoForge 官方获取。Windows 执行 `run.bat`，Linux 用 `sh run.sh`。首次生成 EULA 后自行阅读并同意才继续。停服。
2. 解压 `dist/SinCrown-Eclipse-Pack-0.4.0-server.zip` 到该目录，`mods/`、`config/`、`defaultconfigs/`、`kubejs/` 与启动脚本同级。ZIP 已排除客户端专用 JAR，不含 Java 或加载器。两端已内置相同版本的暮色森林。启动后使用相同版本客户端加入，FTB Teams 建队。
3. 新世界使用 `defaultconfigs/sincrown-server.toml`，已有世界先备份，停服同步到 `<世界>/serverconfig/sincrown-server.toml`，按实例实际配置核对。TOML 和 startup 脚本需重启；数据包与 server 脚本可 `/reload`。不要将测试调阶命令用于正式世界。
4. 测试档 OP（等级 2）检查 `/datapack list enabled`、`/sincrown tier get`、`/scoreboard players get #tier sc_world`、`/sincrown stats`。用 `/sincrown tier set 2`、`4`、`1` 检验门禁、公告与降阶；已三域全通时灾变仍开放。进度不可逆，标签随当前位阶变化。检查 `logs/latest.log`、KubeJS 启动及服务脚本日志。静态验收不替代实际开服测试。

## 工程命令（PowerShell）

从 Git 克隆后，仓库已含罪冕和暮色森林。先执行下面的 `--locked --require-twilight --export-mrpack` 命令补齐其他依赖并生成 `dist/`。路径可换成实际克隆目录和 Python 3.11+ 解释器。

```powershell
Set-Location D:\project\sincrown-modpack
$packPy = 'D:\project\sincrown\.venv\Scripts\python.exe'
& $packPy -B scripts/fetch_mods.py --dry-run
& $packPy -B scripts/fetch_mods.py --dry-run --online
& $packPy -B scripts/fetch_mods.py --locked --require-twilight --export-mrpack
& $packPy -B scripts/validate_modpack.py
node scripts/check_events.js
```

`--locked` 按 `manifests/resolved.json` 复现此次 SHA-512 锁定组合。重新导出含暮色版本可执行 `& $packPy -B scripts/fetch_mods.py --locked --require-twilight --export-mrpack`。要重新查询最新稳定版并拉取，执行 `& $packPy -B scripts/fetch_mods.py`；同一次附加 `--export-mrpack` 生成索引、客户端包和服务端 ZIP。`--with-beta` 额外选装 Sound Physics 测试版，变更档案时去掉 `--locked`。更新前将旧的外部 JAR 移到工程外单独备份；脚本拒绝打包未知或多余 JAR，不会自动删除。保持罪冕本地 JAR 原样。不要直接把联网游玩过的实例作为导出源。

脚本用 Python 3.11+，指定的 3.10 虚拟环境通过 pip 附带的 tomli 兼容；验证另需 JDK 21 的 `javap`、Node.js 和同级主仓库构建产物。默认 Modrinth 查询仅接受正式版。必需库 Player Animator 和 MezzConfig 在此组合只有 beta，按清单白名单选择且在解析时打印。FTB 三件套由官方 Maven 固定版本与摘要，其他 CF 项见 `manifests/mods.json`。`.mrpack` 只内嵌本地与非 Modrinth 的已选 JAR，其他由启动器校验下载。服务端 ZIP 为本地部署副本。文件和用途见 [FILES.md](FILES.md)。
