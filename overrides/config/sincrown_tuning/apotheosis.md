# 神化 / Apothic Attributes · 8.9.1 / 2.11.0 调优模板

实际生效文件为 Paxi 包 `data/apotheosis/affixes/melee/attribute/` 下的两个 JSON。按当前 JAR 的 rarity、operation、exclusive_set 与权重保留结构，仅缩小数值。`vampiric` 按品质上限约 1.33/2/2.67/3.33/4%；`giant_slaying` 史诗/神话 1.25/1.5%。这是单词缀上限，不是全身属性硬顶。版本升级先对照新 JAR 的同名数据，若类型或路径变化，先移出两份覆盖再逐项迁移。不要把百分比填成整数。

若附属宝石仍导致失衡，另以其实际配置限制总吸血目标 6%、当前生命伤害目标 2%，先测暴怒 20% 血时连续 10 秒的回血与魔君击杀时间。未安装神化时没有该数据加载器。
