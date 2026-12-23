# 整合包 v0.4.1 逐文件清单 · 罪冕 v0.4.0

导出时：56 个 JAR；37 个 Modrinth 主项 + 14 个依赖，FTB 官方 Maven 3 个，主模组本地 1 个。暮色森林 4.8.3345 本地 1 个，已内置两端，Sound Physics 为预发布选装。
本清单对应组装后的本地工程。`dist/` 中的两个包附在 GitHub v0.4.1 发布页（下列双端归档 SHA-256 为将 Sophisticated Storage 替换为 Refined Storage 2.0.10 后本地重新导出结果）；`modrinth.index.json` 和其余外部依赖由脚本生成、下载。`.work/` 为本机临时目录，不参与交付。

实测：指定虚拟环境导出、静态校验和 Node 事件模拟均退出 0，19 份工程 JSON/MCMeta、3 TOML、8 SNBT、5 KubeJS。5 章 53 任务、164 个唯一 ID、61 条有效依赖无环；19 个主模组引用（12 进度、5 物品、2 书籍标识），8 个标签路径及 82 项可选第三方引用。Node 事件模拟通过；客户端 56 个 JAR、服务端 48 个 JAR；两包各含一份暮色森林，SHA-256 相同，客户端 47 CDN + 9 直嵌；197 个模组键位、34 个原版键位，74 个世界操作键零冲突。未在实际游戏实例运行。

## SHA-256

- `twilightforest-1.21.1-4.8.3345-universal.jar`：`493da16d10210f9f53a3c33b3d8fcb4ae9b14016ee420d753c894562bd9aba35`
- `sincrown-0.4.0.jar`：`1a8a961428034c76486d3cd74f7d46207273bda365dc45612202fc13dc6e88de`
- `SinCrown-Eclipse-Pack-0.4.1-server.zip`：`33510ce3065179116009c7a2c507f7add46bd2415c744ae47c3a04e07fb15ded`
- `SinCrown-Eclipse-Pack-0.4.1.mrpack`：`aab2f59fd2f0791eddb4e83fb695eba790e0c707245591093a4fe45a7dae601c`

## 工程与产物（107）

|相对路径|用途|
|---|---|
|`.gitignore`|排除外部模组、缓存和导出物|
|`BALANCING.md`|目标区间、经济与词缀调优|
|`dist/SinCrown-Eclipse-Pack-0.4.1-server.zip`|服务端部署包|
|`dist/SinCrown-Eclipse-Pack-0.4.1.mrpack`|客户端导入包|
|`FILES.md`|逐文件清单及静态验收记录|
|`manifests/keybindings.tsv`|全量字节码按键审计、上下文和预设对照|
|`manifests/mods.json`|六组模组、来源、两端、用途和手动放置指引|
|`manifests/resolved.json`|Modrinth 版本、依赖、来源和摘要锁|
|`modrinth.index.json`|启动器下载与端别索引|
|`overrides/config/ftbquests/quests/chapter_groups.snbt`|默认章节组|
|`overrides/config/ftbquests/quests/chapters/01_prologue_eclipse.snbt`|序章·蚀天启示|
|`overrides/config/ftbquests/quests/chapters/02_three_crowns.snbt`|主线·三罪降临|
|`overrides/config/ftbquests/quests/chapters/03_arcana_and_arms.snbt`|支线·秘法与神兵|
|`overrides/config/ftbquests/quests/chapters/04_workshop_and_hearth.snbt`|支线·工坊与烟火|
|`overrides/config/ftbquests/quests/chapters/05_twilight_and_cataclysm.snbt`|终章·异界与灾厄|
|`overrides/config/ftbquests/quests/data.snbt`|FTB 版本 13 与中文回退|
|`overrides/config/ftbquests/quests/lang/zh_cn.snbt`|五章中文标题、任务名与叙事|
|`overrides/config/paxi/datapack_load_order.json`|Paxi 加载顺序|
|`overrides/config/paxi/datapacks/sincrown_eclipse_pack/data/apotheosis/affixes/melee/attribute/giant_slaying.json`|收敛当前生命伤害|
|`overrides/config/paxi/datapacks/sincrown_eclipse_pack/data/apotheosis/affixes/melee/attribute/vampiric.json`|收敛吸血|
|`overrides/config/paxi/datapacks/sincrown_eclipse_pack/data/minecraft/tags/function/load.json`|数据包加载入口|
|`overrides/config/paxi/datapacks/sincrown_eclipse_pack/data/sincrown/tags/damage_type/weapon_hits.json`|持械直接投射白名单|
|`overrides/config/paxi/datapacks/sincrown_eclipse_pack/data/sincrown/tags/entity_type/bosses.json`|第三方首领|
|`overrides/config/paxi/datapacks/sincrown_eclipse_pack/data/sincrown/tags/entity_type/elites.json`|第三方强敌|
|`overrides/config/paxi/datapacks/sincrown_eclipse_pack/data/sincrown/tags/item/greed/blacklist.json`|工业低价品禁入私库|
|`overrides/config/paxi/datapacks/sincrown_eclipse_pack/data/sincrown/tags/item/greed/value_120.json`|跨模组单件 120 档估值|
|`overrides/config/paxi/datapacks/sincrown_eclipse_pack/data/sincrown/tags/item/greed/value_260.json`|跨模组单件 260 档估值|
|`overrides/config/paxi/datapacks/sincrown_eclipse_pack/data/sincrown/tags/item/greed/value_360.json`|跨模组单件 360 档估值|
|`overrides/config/paxi/datapacks/sincrown_eclipse_pack/data/sincrown/tags/item/greed/value_40.json`|跨模组单件 40 档估值|
|`overrides/config/paxi/datapacks/sincrown_eclipse_pack/data/sincrown_pack/advancement/cataclysm_open.json`|灾变任务锚点|
|`overrides/config/paxi/datapacks/sincrown_eclipse_pack/data/sincrown_pack/advancement/tier_2.json`|暮色任务锚点|
|`overrides/config/paxi/datapacks/sincrown_eclipse_pack/data/sincrown_pack/function/load.mcfunction`|初始化世界记分板|
|`overrides/config/paxi/datapacks/sincrown_eclipse_pack/data/sincrown_pack/function/sync_tier.mcfunction`|同步位阶、回收标签、授予锚点|
|`overrides/config/paxi/datapacks/sincrown_eclipse_pack/pack.mcmeta`|数据包 48|
|`overrides/config/sincrown-client.toml`|实时栏、引导和反馈|
|`overrides/config/sincrown-server.toml`|同步的服务器参数与新世界默认值|
|`overrides/config/sincrown_tuning/apotheosis.md`|词缀调优模板|
|`overrides/config/sincrown_tuning/sound_physics_remastered.md`|立体声直通调音模板|
|`overrides/defaultconfigs/sincrown-server.toml`|同步的服务器参数与新世界默认值|
|`overrides/kubejs/client_scripts/sincrown_glossary.js`|客户端首启补载及 O 术语入口|
|`overrides/kubejs/config/sincrown_keys.json`|首启按键补载数据|
|`overrides/kubejs/server_scripts/sincrown_cataclysm.js`|八眼、唤醒与祭坛回锁|
|`overrides/kubejs/server_scripts/sincrown_pack_recipes.js`|三类融合与三条洗涤平衡|
|`overrides/kubejs/server_scripts/sincrown_starter_kit.js`|首次入服物资|
|`overrides/kubejs/startup_scripts/sincrown_progression_gates.js`|重启恢复、进阶广播、暮色旅行、三罪增益|
|`overrides/mods/twilightforest-1.21.1-4.8.3345-universal.jar`|第二幕暮色森林 · both|
|`overrides/mods/Apotheosis-1.21.1-8.9.1.jar`|词缀与重铸 · both|
|`overrides/mods/ApothicAttributes-1.21.1-2.11.0.jar`|伤害与恢复属性 · both|
|`overrides/mods/ApothicEnchanting-1.21.1-1.6.4.jar`|附魔成长 · both|
|`overrides/mods/ApothicSpawners-1.21.1-1.4.0.jar`|刷怪笼调整 · both|
|`overrides/mods/appleskin-neoforge-mc1.21-3.0.9.jar`|饱食信息 · client|
|`overrides/mods/architectury-13.0.12-neoforge.jar`|FTB与武器库接口 · both|
|`overrides/mods/artifacts-neoforge-13.2.5.jar`|探险饰品 · both|
|`overrides/mods/balm-neoforge-1.21.1-21.0.68.jar`|传送石碑依赖 · both|
|`overrides/mods/better-advanced-tooltips-2101.1.0-build.5.jar`|KubeJS 高级提示 · both|
|`overrides/mods/bettercombat-neoforge-2.4.0+1.21.1.jar`|武器动作与连段 · both|
|`overrides/mods/cloth-config-15.0.166-neoforge.jar`|配置界面库 · both|
|`overrides/mods/corpse-neoforge-1.21.1-1.1.22.jar`|远征遗物回收 · both|
|`overrides/mods/create-1.21.1-6.0.10.jar`|机械动力营地 · both|
|`overrides/mods/curios-neoforge-9.6.1+1.21.1.jar`|圣遗物与印记槽 · both|
|`overrides/mods/entityculling-neoforge-1.12.3-mc1.21.1.jar`|遮挡剔除 · client|
|`overrides/mods/FarmersDelight-1.21.1-1.3.4.jar`|料理补给 · both|
|`overrides/mods/ferritecore-7.0.3-neoforge.jar`|内存优化 · both|
|`overrides/mods/ftb-library-neoforge-2101.1.41.jar`|任务界面与SNBT支持 · both|
|`overrides/mods/ftb-quests-neoforge-2101.1.42.jar`|五章任务书 · both|
|`overrides/mods/ftb-teams-neoforge-2101.1.12.jar`|联机小队进度 · both|
|`overrides/mods/fzzy_config-0.7.7+fix1+1.21+neoforge.jar`|武器配置框架 · both|
|`overrides/mods/geckolib-neoforge-1.21.1-4.9.6.jar`|魔君骨骼动画 · both|
|`overrides/mods/irons_lib-1.21.1-2.5.0.jar`|铁魔法公共库 · both|
|`overrides/mods/irons_spellbooks-1.21.1-3.16.5.jar`|铁魔法书、死王与法术养成 · both|
|`overrides/mods/Jade-1.21.1-NeoForge-15.10.6.jar`|方块信息 · both|
|`overrides/mods/jei-1.21.1-neoforge-19.76.1.484.jar`|合成查询 · client|
|`overrides/mods/kotlinforforge-5.13.0-all.jar`|Kotlin 运行时 · both|
|`overrides/mods/kubejs-neoforge-2101.7.2-build.381.jar`|位阶门禁与联动配方 · both|
|`overrides/mods/L_Ender's Cataclysm 1.21.1-3.33.jar`|第四幕灾变讨伐 · both|
|`overrides/mods/lionfishapi-3.1.jar`|灾变动画库 · both|
|`overrides/mods/lithium-neoforge-0.15.4+mc1.21.1.jar`|模拟优化 · both|
|`overrides/mods/mezz_config-1.21.1-neoforge-0.7.6-standalone.jar`|JEI 配置库 · client|
|`overrides/mods/modernfix-neoforge-5.28.0+mc1.21.1.jar`|加载与内存优化 · both|
|`overrides/mods/MouseTweaks-neoforge-mc1.21-2.26.1.jar`|物品整理 · client|
|`overrides/mods/Patchouli-1.21.1-93-NEOFORGE.jar`|罪冕启示录与祭坛投影 · both|
|`overrides/mods/Paxi-1.21.1-NeoForge-5.1.3.jar`|全局数据包加载 · both|
|`overrides/mods/Placebo-1.21.1-9.9.4.jar`|神化底层库 · both|
|`overrides/mods/player-animation-lib-forge-2.0.4+1.21.1.jar`|武器与施法动画 · both|
|`overrides/mods/refinedstorage-neoforge-2.0.10.jar`|营地仓储（精致存储） · both|
|`overrides/mods/rhino-2101.2.7-build.85.jar`|KubeJS 脚本引擎 Rhino · both|
|`overrides/mods/simplyswords-neoforge-1.70.2-1.21.1.jar`|异型武器与流派 · both|
|`overrides/mods/SimplyTooltips-neoforge-0.1.5.jar`|神兵提示库 · both|
|`overrides/mods/sincrown-0.4.0.jar`|世界堕落位阶、三罪与跨系技能 · both|
|`overrides/mods/sodium-neoforge-0.8.15+mc1.21.1.jar`|区块渲染 · client|
|`overrides/mods/sophisticatedbackpacks-1.21.1-3.26.27.2292.jar`|远征背包 · both|
|`overrides/mods/sophisticatedcore-1.21.1-1.5.52.2544.jar`|精妙系列共享库 · both|
|`overrides/mods/Structory_26.2_v1.3.7.jar`|地表遗迹 · both|
|`overrides/mods/waystones-neoforge-1.21.1-21.1.48.jar`|营地传送网络 · both|
|`overrides/mods/xaerominimap-neoforge-1.21.1-26.6.0.jar`|近距导航 · client|
|`overrides/mods/xaeroworldmap-neoforge-1.21.1-1.47.0.jar`|世界地图 · client|
|`overrides/mods/YungsApi-1.21.1-NeoForge-5.1.9.jar`|YUNG 系列与 Paxi 接口 · both|
|`overrides/mods/YungsBetterDungeons-1.21.1-NeoForge-5.1.4.jar`|地牢补给 · both|
|`overrides/mods/YungsBetterMineshafts-1.21.1-NeoForge-5.1.1.jar`|矿井探索 · both|
|`overrides/mods/YungsBetterNetherFortresses-1.21.1-NeoForge-3.1.5.jar`|下界要塞 · both|
|`overrides/mods/YungsBetterStrongholds-1.21.1-NeoForge-5.1.3.jar`|要塞重制 · both|
|`overrides/options.txt`|仅按键的客户端预设|
|`README.md`|安装、按键、联机、四幕与复现命令|
|`scripts/audit_keys.py`|递归扫描 JAR、生成审计表和客户端按键预设|
|`scripts/check_events.js`|Node 模拟事件回归|
|`scripts/fetch_mods.py`|解析、下载、验签摘要、客户端与服端导出|
|`scripts/validate_modpack.py`|JAR、资源、任务图、依赖和双端归档自检|
