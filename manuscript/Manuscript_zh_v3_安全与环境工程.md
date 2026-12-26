> 中文投稿稿 v3（《安全与环境工程》匿名审稿正文版，作者信息见单独作者信息页）

# 英国报告工伤的行业与事故机制负担错位及报告口径致死份额梯度：基于HSE RIDDOR 2014/15—2024/25年数据的生态描述性分析

**中图分类号：** X928　　**文献标志码：** A

## 摘要

【目的】量化英国报告工伤在行业与事故机制两端的致命与非致死负担错位及报告口径致死份额梯度。【方法】分析HSE RIDKIND表2014/15至2024/25年14个SIC主行业与16类事故机制的汇总计数（致命表含雇员与自雇者，非致死表只含雇员），计算报告口径致死份额、Wilson区间、负担错位指数与shift-share分解，并做雇员口径、含2025/26p与剔除疫情年的敏感性及RIDIND与LFS外部对照。【结果】11年合计致命1,497人、非致死720,618人，致死份额0.207%（95% CI 0.197至0.218）。机制层与行业层负担错位指数分别为64.92与47.16个百分点。溺亡与窒息致死份额29.496%最高，搬运0.005%最低，两端份额Spearman相关-0.065（探索性描述）。建筑业占致命28.32%而占非致死6.66%，农业19.51%对1.20%，卫生与社会工作0.87%对18.32%。致命由142降至128的降幅分解为非致死计数效应-33.24、致死比效应+29.23与交互-9.99。【结论】致命与非致死负担在行业和机制两端明显错位，按伤害总量排序会误读致死负担排序，年度致命下降伴随致死份额上升。

**关键词：** 安全工程，工伤统计，事故机制，负担错位，致死份额，英国RIDDOR

## Abstract

**Purpose:** To quantify the mismatch between fatal and non-fatal reported injuries across industries and accident mechanisms in Great Britain and the reported fatal-share gradient across mechanisms. **Methods:** HSE RIDKIND tables were analysed for 14 SIC 2007 sections and 16 accident mechanisms over 11 years, 2014/15 to 2024/25. Reported fatal shares with Wilson 95% confidence intervals, the burden mismatch index, exploratory Spearman rank correlations and a shift-share decomposition were calculated. Sensitivity analyses covered the employee-only numerator, inclusion of 2025/26p, exclusion of pandemic years, and external comparisons with RIDIND rates and Eurostat LFS self-reports. **Results:** Over the 11 years there were 1,497 fatal and 720,618 non-fatal reported injuries, a reported fatal share of 0.207% (95% CI 0.197 to 0.218). The mechanism-level and industry-level burden mismatch indices were 64.92 and 47.16 percentage points. Drowning or asphyxiation had the highest fatal share (29.496%) and handling, lifting or carrying the lowest (0.005%). The exploratory Spearman correlation between fatal and non-fatal shares was -0.065 for mechanisms and 0.163 for industries. Construction accounted for 28.32% of fatal but 6.66% of non-fatal injuries, agriculture for 19.51% versus 1.20%, and human health and social work for 0.87% versus 18.32%. The decline in fatal injuries from 142 to 128 was decomposed into a non-fatal count effect of -33.24, a lethality-ratio effect of +29.23 and an interaction of -9.99. **Conclusions:** Fatal and non-fatal burdens were markedly mismatched across mechanisms and industries. Ranking by total reported injuries misreads the ranking of fatal burden, and the annual decline in fatal counts coincided with a rise in the reported fatal share.

**Keywords:** Safety engineering; Occupational injury statistics; Accident mechanism; Burden mismatch; Fatal share; RIDDOR

## 1 引言

工作相关伤害报告统计是职业安全监管、资源分配与预防优先排序的基础。英国健康与安全执行局（Health and Safety Executive，HSE）按照《伤害、疾病和危险事故报告规程》（Reporting of Injuries, Diseases and Dangerous Occurrences Regulations，RIDDOR）汇集工作相关伤害。2013 年 10 月 RIDDOR 修订把非致死报告门槛由超过 3 天缺勤改为超过 7 天缺勤，现行系列自 2014/15 年起全部处于修订之后[1]。HSE 以 RIDKIND 与 RIDIND 两个统计产品发布数据[2-3]。RIDKIND 将致命伤害与非致死伤害分表发布，Table 1 为致命伤害，含雇员与自雇者，Table 2 为非致死伤害，只含雇员，按超过 7 天缺勤与指定伤害分别记录[2]。分表发布使读者容易只用其中一个表判断负担轻重：致命人数最多的机制未必报告口径致死份额最高，非致死人数最多的行业未必是致命负担最重的行业。把两表在同一 RIDDOR 发布表口径下对齐（致命表含雇员与自雇者，非致死表只含雇员），同时比较行业与事故机制两个维度上的致命与非致死分布，是理解报告工伤负担结构的必要前提。

国外职业伤害研究多聚焦单一行业、单一机制或单一国家死亡构成。Chartres 等基于 HSE 农林渔业致命伤害数据报告了 2010—2023 年牲畜致人死亡[4]。Win 等描述了文莱工作场所死亡构成，建筑与高处坠落居首[5]。Winge 与 Albrechtsen 分析了挪威建筑业事故类型与屏障失效[6]。Hawkins 与 Chavarria 报告了美国卫生与社会救助行业 2011—2019 年致死伤害[7]。Nazarihaghighipashaki 等分析了渔业、农业与林业 2010—2015 年致死伤害[8]。Rodríguez-Acosta 等分析了美国工作相关机动车死亡[9]。Solomon 等以邮政调查分析英国农业非致死伤害[10]，Peatie 等分析了英国建筑业物体坠落安全绩效的障碍[11]。Jabbour 等比较职业医师与全科医师报告的工伤数据[12]。Evans 分析英国平交道口长序列致命事故[13]，Philipsen 讨论工伤补偿与预防激励[14]。在报告质量方面，Kyung 等系统综述指出工伤与疾病低报普遍且影响因素多样[15]，Dodoo 与 Al-Samarraie 系统综述归纳了职业伤害与死亡的影响因素[16]，Lilley 等评估了新西兰 30 年立法改革与工人死亡变化[17]。上述研究多聚焦于单行业与单机制，或以死亡构成为主，未在同一 RIDDOR 发布表口径下对齐致命与非致死两端并量化跨行业与跨机制的负担错位。

国内研究多按事故类型、事故致因或死亡人口组织。2021 年，李悦等基于我国事故灾难统计数据分析了 1978—2018 年事故灾难死亡人口的时空分布，指出统计口径与统计制度会影响事故形势判断与防控重点[18]。2024 年，晋良海等对近 10 年 300 起建筑工程施工事故调查报告作文本挖掘与共现特征分析[19]。2024 年，钟化雨等用对应分析刻画流程行业事故致因与事故等级、事故类型及行业之间的关联[20]。这些工作深化了事故致因与死亡统计的认识，但较少在同一 RIDDOR 发布表口径下同时比较行业与事故机制两端的致命与非致死构成差异。

综上，已有文献缺少以 RIDKIND 行业乘机制双表对齐为基础的报告口径致死份额矩阵、负担错位测度与年度构成分解。本文使用 HSE RIDKIND 2014/15 至 2024/25 共 11 个年度、14 个 SIC 2007 主行业与 16 类事故机制的汇总计数，回答三项问题：第一，致命与非致死分布在行业和事故机制两端是否错位，幅度多大。第二，各事故机制的报告口径致死份额如何分层，其不确定性如何。第三，2014/15 至 2024/25 年致命人数由 142 降至 128 的构成来源是什么。本文的增量在于把两表对齐后的报告口径致死份额、占致命份额与占非致死份额错位差、负担错位指数、交叉格最小计数规则与 shift-share 分解组合为可复现的测量框架，并以 RIDIND 同源率与 Eurostat 劳动力调查（LFS）自报比例作外部对照[21]。研究为公开汇总行政数据的描述性生态分析，按 STROBE 清单报告[22]，不估计个体风险与因果效应。

## 2 数据与方法

### 2.1 数据来源与口径

RIDKIND[2] Table 1 与 Table 2 覆盖 2014/15 至 2025/26 共 12 个年度，每年度为 4 月 1 日至次年 3 月 31 日，含 16 类事故机制与 14 个 SIC 2007 主行业（A、B、C、D、E、F、G、H、I、J-N、O、P、Q、R-U），另有 All industries 合计与 Z 行业缺失行。两表机制清单逐一相同，14 个主行业完全对齐。年度闭合核对显示 Table 1 的 All industries 致命人数等于 14 个行业合计加 Z 行，Table 2 的 All industries 非致死人数等于 14 个行业合计，12 个年度差值均为 0。2024/25r 为修订值，2025/26p 为临时值，最终数据预计 2027 年确定。主分析锁定 2014/15 至 2024/25 共 11 个年度并剔除 2025/26p，空白单元格按源表说明记 0。

RIDIND[3] Table 1 给出每 10 万工作者致命率，Table 3 给出每 10 万雇员非致死率，用于同源部门层外部对照。RIDIND 的 J-N 与 R-U 同时提供子部门与合并行，本文统一取合并行与 RIDKIND 对齐，不拆子部门。

本文所称同一 RIDDOR 发布表口径即 RIDDOR 报告口径，致命表含雇员与自雇者，非致死表只含雇员，两表人群并不完全一致。报告口径存在四项需并列说明的边界。第一，非致死伤害存在明显低报，HSE 注记估计约一半被报告，且不同行业的报告水平可能不同，因此报告口径致死份额只表示报告数据内部的负担构成，不是个体条件死亡概率。第二，致命表含自雇者，非致死表只含雇员，二者人群不完全一致。第三，非致死表排除铁路与海上作业，且自 2024/25 年起排除 ONR 管辖工作场所（此前每年不足 100 例），致命表运输仓储行业含铁路致命。第四，2015/16 年起 Q 部门排除英格兰 CQC 注册卫生与社会照护场所患者与使用者死亡，2019/20 至 2021/22 年受新冠疫情影响，2020/21 与 2021/22 年就业分母含临时离岗者。2013 年 10 月 RIDDOR 修订早于本系列起点，系列内无报告门槛定义断点。

### 2.2 指标与统计方法

以 F 表示致命工伤人数（workers 口径，含雇员与自雇），N 表示报告非致死雇员人数。报告口径致死份额按式(1)计算：

$$
FS_i=\frac{F_i}{F_i+N_i}\times 100\%
$$

式(1)同时给出 Wilson 95% 置信区间。占致命份额为第 i 个单位的 F_i 占全部 F 的百分比，占非致死份额为 N_i 占全部 N 的百分比，错位差为两者之差（百分点，pp）。负担错位指数按式(2)计算：

$$
BMI=\frac{1}{2}\sum_i \left|p_{i}^{F}-p_{i}^{N}\right|
$$

式(2)中 p_i^F 与 p_i^N 分别为占致命份额与占非致死份额，BMI 取 0 至 100 个百分点，0 表示两分布完全一致，数值越大错位越强。另计算两端份额的 Spearman 秩相关。

雇员口径敏感性把 F 替换为致命伤害中的雇员人数，N 不变。2014/15 至 2024/25 年致命人数变化的构成分解按 F = Σ N_i r_i、r_i = F_i/N_i 做 shift-share：

$$
\Delta F=\sum_i \Delta N_i r_{i,1}+\sum_i N_{i,1}\Delta r_i+\sum_i \Delta N_i \Delta r_i
$$

三项依次为非致死计数效应、致死比效应与交互效应，属算术分解，不作因果解释。

交叉格展示采用锁定最小计数规则：14 个行业乘 16 类机制在 11 年汇总共 224 个交叉格，只有致命人数不少于 10 且非致死人数不少于 1000 的格才单独报告致死份额，其余格被压制并在所属行业内部合并为 Other mechanisms (merged below threshold) 一行。该门槛由阶段 2 分析计划预先锁定且非事后调整，用于压低小分母格的 Wilson 区间宽度并覆盖主要负担，避免少量病例格主导排序。分析全部在 Python 3.14 完成，使用 openpyxl、csv 与 json 标准库，结果文件保存全部中间量。全部分析为确定性计算，无随机抽样与随机种子。分析计划与数据字典在阶段 2 预先锁定并连同分析脚本存档于公开仓库（见声明），未做未声明的多重检验。研究纳入全部可得的年度与行业机制汇总计数，未进行先验样本量或功效计算。

### 2.3 外部对照与敏感性

共做三项主敏感性与两项外部对照。第一，雇员口径。第二，含 2025/26p 的 12 年合并（2025/26p 有 1 例行业缺失 Z 行，14 行业合计 1,622 例，另 1 例单列）。第三，剔除 2020/21 与 2021/22 疫情年，余 9 个年度。第四，RIDIND 同源率对照，核对 2014/15 与 2024/25 年的年度总计数是否一致，并计算部门层致命率与非致死率的 Spearman 秩相关，以及 RIDKIND 行业致死份额与 RIDIND 致命率的秩相关。第五，Eurostat LFS 自报过去 12 个月工伤的就业人员百分比（表 hsw_ac1，15—64 岁，男女合计）[21]，取英国 2007、2013、2020 年与 EU27 同期数值，与英国 RIDDOR 非致死报告率（每 10 万雇员换算为百分比）计算量级比，仅作低报与口径参照，不作等价验证。英国 2020 年 LFS 该单元无值，按缺失如实记录。

### 2.4 报告规范与定位

本文为全国汇总报告数据的描述性生态分析，遵循 STROBE 声明[22]。样本流、口径变化、缺失与排除理由在 2.1 节与 3.6 节报告。研究不估计个体死亡概率，不识别因果效应，结论限定在 RIDDOR 报告数据内部的构成比较。

## 3 结果

### 3.1 总体水平与年度变化

2014/15 至 2024/25 年 11 个年度，英国 RIDDOR 报告工伤共致命 1,497 人（雇员 1,015 人、自雇 482 人）、非致死 720,618 人，报告口径致死份额 0.207%（95% CI 0.197 至 0.218），约每 482.4 例报告伤害对应 1 例死亡。雇员口径的致死份额为 0.141%。

年度序列显示，致命人数由 2014/15 年的 142 人降至 2024/25 年的 128 人（-9.9%），非致死人数由 75,919 人降至 59,931 人（-21.1%），致死份额由 0.1867%（95% CI 0.158 至 0.220）升至 0.2131%（95% CI 0.179 至 0.253），上升 0.0264 个百分点。2020/21 年非致死人数降至 51,229 人，致死份额升至 0.2822%（95% CI 0.240 至 0.332）的峰值。2025/26p 临时值为致命 126 人、非致死 58,298 人、致死份额 0.2157%。年度汇总见补充表 S1。

### 3.2 事故机制维度的报告口径致死份额梯度与负担错位

表 1 给出 16 类事故机制的 11 年汇总结果，图 1 给出致死份额与错位差的分布。机制之间的报告口径致死份额跨度超过 29 个百分点。溺亡与窒息最高，为 29.496%（41/139，95% CI 22.55 至 37.55）。第二至第四位为爆炸 5.976%（30/502，95% CI 4.22 至 8.40）、挤压 5.614%（154/2,743，95% CI 4.81 至 6.54）与电击 2.692%（59/2,192，95% CI 2.09 至 3.46）。死亡人数最多的机制是高处坠落 404 人（占致命 26.99%），其致死份额为 0.703%，只排第七位。车辆撞击 270 人（18.04%，致死份额 1.68%）与飞来或移动物体打击 215 人（14.36%，0.29%）分列死亡人数第二与第三。致死份额最低的机制是搬运与提举 0.005%，滑倒与绊倒 0.01%，暴力 0.024%，其他事故 0.061%。

按占非致死份额看，滑倒与绊倒 214,438 人（29.76%）与搬运与提举 142,324 人（19.75%）合计占非致死的 49.51%，两者致死份额都不足 0.02%。错位差最大的正向机制为高处坠落 +19.08 个百分点、车辆撞击 +15.85 个百分点与挤压 +9.93 个百分点，最大的负向机制为滑倒与绊倒 -28.29 个百分点、搬运与提举 -19.28 个百分点与其他事故 -8.39 个百分点。机制层负担错位指数为 64.92 个百分点，占致命份额与占非致死份额的 Spearman 秩相关为 -0.065。该秩相关为探索性描述，机制数仅 16、样本量小且未计算区间，不作推断性结论。11 年致命人数不足 20 的机制有火灾 15 人、暴力 14 人、有害物质 13 人与搬运 7 人，仅作小计数提示，不删除。作为简单排序基准，按致命人数降序时高处坠落居第 1，按报告口径致死份额降序时仅列第 7，按非致死人数降序时滑倒与绊倒居首而致死份额接近最低。

表 1 2014/15—2024/25年英国RIDDOR报告工伤16类事故机制的致死份额与负担错位

**Table 1** Reported fatal share and burden mismatch across 16 accident mechanisms, Great Britain, 2014/15–2024/25

| 事故机制 | 致命人数 | 非致死人数 | 致死份额/%（95% CI） | 占致命/% | 占非致死/% | 错位差/pp |
|---|---:|---:|---|---:|---:|---:|
| 高处坠落 Falls from a height | 404 | 57,031 | 0.703（0.64–0.78） | 26.99 | 7.91 | 19.08 |
| 车辆撞击 Struck by moving vehicle | 270 | 15,804 | 1.68（1.49–1.89） | 18.04 | 2.19 | 15.85 |
| 飞来或移动物体打击 Struck by moving object | 215 | 73,979 | 0.29（0.25–0.33） | 14.36 | 10.27 | 4.09 |
| 挤压或倒塌 Trapped by collapsing/overturning | 154 | 2,589 | 5.614（4.81–6.54） | 10.29 | 0.36 | 9.93 |
| 运动机械接触 Contact with moving machinery | 123 | 26,270 | 0.466（0.39–0.56） | 8.22 | 3.65 | 4.57 |
| 电击 Contact with electricity | 59 | 2,133 | 2.692（2.09–3.46） | 3.94 | 0.30 | 3.64 |
| 其他事故 Other kind of accident | 52 | 85,486 | 0.061（0.05–0.08） | 3.47 | 11.86 | -8.39 |
| 动物致伤 Injured by an animal | 50 | 7,247 | 0.685（0.52–0.90） | 3.34 | 1.01 | 2.33 |
| 溺亡与窒息 Drowning or asphyxiation | 41 | 98 | 29.496（22.55–37.55） | 2.74 | 0.01 | 2.73 |
| 爆炸 Exposure to an explosion | 30 | 472 | 5.976（4.22–8.40） | 2.00 | 0.07 | 1.93 |
| 撞击固定物 Strike against fixed object | 28 | 25,897 | 0.108（0.07–0.16） | 1.87 | 3.59 | -1.72 |
| 滑倒与绊倒 Slips, trips or falls on same level | 22 | 214,438 | 0.01（0.01–0.02） | 1.47 | 29.76 | -28.29 |
| 火灾 Exposure to fire | 15 | 1,689 | 0.88（0.53–1.45） | 1.00 | 0.23 | 0.77 |
| 暴力 Acts of violence | 14 | 57,406 | 0.024（0.01–0.04） | 0.94 | 7.97 | -7.03 |
| 有害物质 Exposure to harmful substance | 13 | 7,755 | 0.167（0.10–0.29） | 0.87 | 1.08 | -0.21 |
| 搬运与提举 Injured while handling, lifting or carrying | 7 | 142,324 | 0.005（0.00–0.01） | 0.47 | 19.75 | -19.28 |

注：按致命人数降序排列。致死份额为式(1)的报告口径致死份额，括号内分母为 F+N，如正文 41/139 中 F 为 41、N 为 98，95% CI 为 Wilson 区间。错位差为占致命份额减占非致死份额（百分点）。

### 3.3 行业维度的负担错位

表 2 与图 2 给出 14 个 SIC 主行业的结果。报告口径致死份额最高的是农业、林业与渔业 3.275%（292/8,916，95% CI 2.92 至 3.67），其次为采矿与采石 1.237%（17/1,374，95% CI 0.77 至 1.97）与建筑业 0.876%（424/48,396，95% CI 0.80 至 0.96）。最低的是教育 0.017% 与卫生与社会工作 0.010%。建筑业占全部致命 28.32%，占全部非致死 6.66%，错位差 +21.66 个百分点，为正向最大。农业占致命 19.51% 而占非致死 1.20%，差 +18.31 个百分点。卫生与社会工作占非致死 18.32%（132,029 人）却只占致命 0.87%（13 人），错位差 -17.45 个百分点，为负向最大。制造、运输、批发零售、住宿餐饮、公共管理、教育、卫生与社会工作及 R-U 的错位差均为负，分别为 -3.81、-2.59、-5.22、-5.36、-4.18、-6.13、-17.45 与 -2.43 个百分点。

行业层负担错位指数为 47.16 个百分点，占致命份额与占非致死份额的 Spearman 秩相关为 0.163。该秩相关同样为探索性描述，行业数仅 14，不作推断性结论。按非致死人数排序卫生与社会工作居第一，按致命人数排序建筑业居第一，两张排序不是同一张表。2024/25 单年方向与 11 年一致：建筑业致命 35 人，占致命 27.34% 对占非致死 6.26%（+21.08 个百分点），农业致命 23 人，占致命 17.97% 对 1.23%（+16.74 个百分点），卫生与社会工作致命 3 人，占致命 2.34% 对 19.03%（-16.69 个百分点）。

表 2 2014/15—2024/25年英国RIDDOR报告工伤14个SIC主行业的致死份额与负担错位

**Table 2** Reported fatal share and burden mismatch across 14 SIC sections, Great Britain, 2014/15–2024/25

| 行业（SIC 2007） | 致命人数 | 非致死人数 | 致死份额/%（95% CI） | 占致命/% | 占非致死/% | 错位差/pp |
|---|---:|---:|---|---:|---:|---:|
| A 农林渔 Agriculture, forestry and fishing | 292 | 8,624 | 3.275（2.92–3.67） | 19.51 | 1.20 | 18.31 |
| B 采矿与采石 Mining and quarrying | 17 | 1,357 | 1.237（0.77–1.97） | 1.14 | 0.19 | 0.95 |
| C 制造 Manufacturing | 201 | 124,255 | 0.162（0.14–0.18） | 13.43 | 17.24 | -3.81 |
| D 电力燃气 Electricity, gas supply | 11 | 3,135 | 0.35（0.20–0.62） | 0.73 | 0.44 | 0.29 |
| E 供水排水与废弃物 Water supply, waste | 76 | 21,877 | 0.346（0.28–0.43） | 5.08 | 3.04 | 2.04 |
| F 建筑 Construction | 424 | 47,972 | 0.876（0.80–0.96） | 28.32 | 6.66 | 21.66 |
| G 批发零售 Wholesale and retail trade | 103 | 87,199 | 0.118（0.10–0.14） | 6.88 | 12.10 | -5.22 |
| H 运输仓储 Transportation and storage | 155 | 93,251 | 0.166（0.14–0.19） | 10.35 | 12.94 | -2.59 |
| I 住宿餐饮 Accommodation and food service | 18 | 47,305 | 0.038（0.02–0.06） | 1.20 | 6.56 | -5.36 |
| J-N 信息金融专业与行政支持 | 122 | 30,521 | 0.398（0.33–0.47） | 8.15 | 4.24 | 3.91 |
| O 公共管理 Public administration and defence | 26 | 42,658 | 0.061（0.04–0.09） | 1.74 | 5.92 | -4.18 |
| P 教育 Education | 8 | 48,013 | 0.017（0.01–0.03） | 0.53 | 6.66 | -6.13 |
| Q 卫生与社会工作 Human health and social work | 13 | 132,029 | 0.010（0.01–0.02） | 0.87 | 18.32 | -17.45 |
| R-U 艺术娱乐与其他服务 | 31 | 32,422 | 0.096（0.07–0.14） | 2.07 | 4.50 | -2.43 |

注：按 SIC 2007 主行业字母顺序排列。J-N 含信息通信、金融保险、房地产、专业科技与行政支持服务，R-U 含艺术娱乐、其他服务、家庭雇主与境外组织活动。致死份额为式(1)的报告口径致死份额，括号内分母为 F+N，如正文 292/8,916 中 F 为 292、N 为 8,624，95% CI 为 Wilson 区间。错位差为占致命份额减占非致死份额（百分点）。

### 3.4 2014/15至2024/25年致命变化的构成分解

2014/15 至 2024/25 年致命人数净降 14 人。行业层 shift-share 分解给出非致死计数效应 -33.24 人、致死比效应 +29.23 人与交互效应 -9.99 人，三项合计 -14.00 人。机制层三项依次为 -26.02、+20.40 与 -8.37 人，合计 -14.00 人。表 3 与图 3 给出两层分解汇总。

行业层贡献最大的是农业 -9 人（致命由 32 人降至 23 人，非致死由 911 人降至 735 人，计数效应 -6.18 与致死比效应 -3.49），制造 -7 人（致命 18 人降至 11 人，非致死 13,479 人降至 8,927 人，计数效应 -6.08 与致死比效应 -1.39）。批发零售与 J-N 各 +3 人，主要来自致死比效应 +8.86 与 +6.90。建筑业净变化为 0 人（35 人维持 35 人），内部却是非致死计数效应 -9.52 人、致死比效应 +13.08 人与交互 -3.56 人相互抵消。运输仓储净 +1 人，同样由计数效应 -3.35 人与致死比效应 +5.50 人相抵。机制层中，溺亡与窒息 -7 人（致死比由 0.733 降至 0.308），高处坠落 -6 人（计数效应 -8.17 人），动物致伤 -4 人，机械 -3 人，车辆 -3 人，撞击固定物与电击各 +3 人，滑倒 +2 人。可见致命总数的温和下降背后存在幅度更大的反向构成运动。

表 3 2014/15至2024/25年英国RIDDOR致命工伤变化的shift-share分解（人）

**Table 3** Shift-share decomposition of the change in fatal reported injuries, Great Britain, 2014/15–2024/25 (persons)

| 层级 | 2014/15致命 | 2024/25致命 | Δ致命 | 非致死计数效应 | 致死比效应 | 交互效应 |
|---|---:|---:|---:|---:|---:|---:|
| 行业层（14个主行业） | 142 | 128 | -14 | -33.24 | 29.23 | -9.99 |
| 机制层（16类机制） | 142 | 128 | -14 | -26.02 | 20.40 | -8.37 |

注：Δ致命 = 非致死计数效应 + 致死比效应 + 交互效应，三层效应按式(3)计算，行业层与机制层均以 A-U 合计口径给出。行业层计数效应为 -33.24 与致死比效应 29.23，二者与交互项相加为 -14.00。机制层分项经四舍五入显示，-26.02+20.40-8.37=-13.99，合计以未舍入值 -14.00 为准。shift-share 使用致命 workers 口径 F 与非致死 employees 口径 N，r_i=F_i/N_i 属混合口径，不能解释为同一人群的致死概率。三项分项为算术分解结果，不是因果或行为效应。

### 3.5 敏感性分析与外部对照

三项敏感性分析均未改变主结论方向与量级。雇员口径下致命 1,015 人，致死份额 0.141%，机制层与行业层负担错位指数分别为 62.48 与 37.80 个百分点，较主口径低 2.44 与 9.36 个百分点，变化最大的机制为溺亡与窒息（-7.896 个百分点），最大的行业为农业（-2.095 个百分点），建筑业雇员口径致死份额 0.537%，农业 1.180%。含 2025/26p 后致命 1,623 人（14 行业 1,622 人与 Z 行 1 人），非致死 778,916 人，致死份额 0.208%，机制层与行业层错位指数为 64.87 与 46.53 个百分点，最大份额变化为 0.31 与 0.64 个百分点。剔除 2020/21 与 2021/22 疫情年后余 9 个年度，致命 1,229 人，非致死 606,908 人，致死份额 0.202%，机制层与行业层错位指数为 64.62 与 47.23 个百分点，最大份额变化为 0.76 与 0.58 个百分点。三项敏感性完整结果见补充表 S4。

RIDIND 同源率对照显示，2014/15 年全部行业致命率 0.46/10 万工作者、非致死率 292.0/10 万雇员，2024/25 年为 0.38 与 211.0，两年 RIDIND 与 RIDKIND 的致命、非致死总计数完全一致。部门层 RIDIND 致命率与非致死率的 Spearman 秩相关 2014/15 年为 0.569，2024/25 年为 0.636，RIDKIND 行业致死份额与 RIDIND 致命率的秩相关为 0.829 与 0.88。2024/25 年部门致命率最高的为农业 8.23、建筑 1.66、供水 1.65 与运输 1.08，最低的为电力燃气与公共管理 0.00，非零率行业中最低的为教育 0.03 与住宿餐饮、卫生与社会工作各 0.06。非致死率最高的为供水 795、运输 653、农业 530 与制造 366，最低的为信息金融与行政支持 41（均每 10 万雇员）。两套率的分母不同，量纲不可直接相比，只作部门排序对照。

LFS 异源对照显示，英国自报过去 12 个月工伤比例 2007 年与 2013 年均为 3.2%，2020 年无值，EU27 三年分别为 3.2%、2.8% 与 2.3%。英国 RIDDOR 非致死报告率 2014/15 年为 0.292%、2020/21 年为 0.185%、2024/25 年为 0.211%。RIDDOR 报告率与 LFS 自报比例之比依次为 0.091（英国 LFS 2013 对 RIDDOR 2014/15）、0.08（EU27 LFS 2020 对 RIDDOR 2020/21）、0.066（英国 LFS 2013 对 RIDDOR 2024/25）与 0.092（EU27 LFS 2020 对 RIDDOR 2024/25），即 RIDDOR 非致死报告率约为 LFS 自报的 7% 至 9%。上述比值跨年份与地域错配，英国 LFS 2013 对 RIDDOR 2014/15 与 2024/25，EU27 LFS 2020 对英国 RIDDOR，仅作低报量级参照，不构成英国同期估计或等价验证。

### 3.6 交叉格最小计数与合并展示

14 个行业乘 16 类机制经 11 年汇总形成 224 个交叉格。致命人数为 0 的格 80 个，1 至 4 例 86 个，5 至 9 例 21 个，10 例及以上 37 个。非致死人数不足 100 的格 62 个，100 至 999 例 73 个，1000 例及以上 89 个。按锁定规则（致命不少于 10 例且非致死不少于 1000 例）可单独报告致死份额的格只有 21 个，被压制 203 个，21 个可报告格覆盖全部致命的 50.3% 与全部非致死的 17.81%。14 个行业中有 7 个行业出现至少 1 个可报告格（A 1 个、C 4 个、E 2 个、F 5 个、G 4 个、H 3 个、J-N 2 个），其余 7 个行业全部机制被压制并合并为一行。

不设门槛时，224 个交叉格中致命人数为 0 的 80 格与 1 至 4 例的 86 格会主导排序，非致死 100 例及以上仍有农业车辆撞击 23.313%（76/326，非致死 250 例）与建筑挤压 12.695%（57/449，非致死 392 例）这类小分母格。设门槛后，21 个可报告格中致死份额较高的为建筑车辆撞击 3.774%（40/1,060）、农业高处坠落 3.758%（41/1,091）与建筑高处坠落 2.286%（216/9,447，95% CI 2.004 至 2.608），其后为供水车辆撞击 2.202%（24/1,090）与运输车辆撞击 1.057%（52/4,918）。上述分数的分母均为 F+N，即该格致命人数与非致死人数之和。完整交叉格见补充表 S2。

## 4 讨论

### 4.1 主要发现

本文在同一 RIDDOR 发布表口径下对齐致命与非致死两端，得到三点发现。第一，机制层与行业层均存在明显负担错位，负担错位指数分别为 64.92 与 47.16 个百分点，占致命份额与占非致死份额的探索性秩相关分别为 -0.065 与 0.163，接近零或偏低，说明用非致死负担排序代替致命负担排序会明显错配。第二，机制致死份额层级与致命人数排序不是同一张表，溺亡与窒息、爆炸、挤压、电击的致死份额居前，而死亡人数最多的高处坠落 404 例（占致命 26.99%）致死份额仅 0.703%。第三，2014/15 至 2024/25 年致命净降 14 人，背后是非致死计数效应 -33.24 人与致死比效应 +29.23 人的反向抵消，同期致死份额由 0.1867% 升至 0.2131%。

### 4.2 可能解释与竞争性解释

第一条竞争性解释是行业间报告水平差异。非致死低报约一半且不同行业报告水平可能不同[15]，若错位主要来自报告差异，雇员口径与 LFS 自报对照会改变幅度。实测雇员口径下机制层与行业层错位指数降至 62.48 与 37.80 个百分点，LFS 对照提示 RIDDOR 非致死报告率约为自报的 7% 至 9%，但该比值跨年份与地域错配，且与报告门槛和覆盖口径不可分离，不能用来分离门槛效应与真实低报，错位方向与量级仍保持，建筑与农业的高致死份额方向未变。因此报告差异可能调节幅度，不足以单独解释错位方向。

第二条竞争性解释是劳动力暴露构成差异，包括自雇比例与作业类型差异。可检验含义是，以 RIDIND 每 10 万工作者率替换计数份额后行业排序应大部分保持。实测 RIDKIND 行业致死份额与 RIDIND 致命率的秩相关为 0.829 与 0.88，部门致命率与非致死率的秩相关为 0.569 与 0.636，只提供部门层一致性参考。RIDIND 只有部门层没有机制维度，且行业致死份额仍含非致死计数，因此不能检验机制层的暴露差异，只在部门层与暴露构成解释相容。

第三条竞争性解释是机制本身致死性的真实差异，如溺亡与窒息、爆炸、挤压、电击等机制在作业情境中造成快速致命后果。可检验含义是同一机制在不同行业与年份应保持较高致死份额，但机制层 11 年只有 1,497 例死亡，几个高致死份额机制计数较小，溺亡与窒息 41 例、爆炸 30 例，置信区间较宽，不能据此作因果推断。

### 4.3 与既有研究的关系

既有文献多聚焦单行业、单机制或单一国家死亡构成。Chartres 等只分析农业牲畜致人死亡[4]，Win 等只描述文莱死亡构成[5]，Winge 与 Albrechtsen 聚焦挪威建筑业[6]，Hawkins 与 Chavarria 聚焦美国卫生与社会救助行业[7]，Nazarihaghighipashaki 等聚焦渔业农业林业[8]，本文则在 14 个行业与 16 类机制的联合框架下同时比较两端，与单行业或单机制研究互补。Solomon 等与 Peatie 等分别讨论农业与建筑业非致死伤害及物体坠落障碍[10-11]，与本文非致死高份额机制的结果相互印证，但未与致命端对齐。

国内研究中，晋良海等对建筑工程施工事故致因的共现分析解释了建筑业的致因耦合特征[19]。本文测得建筑业占致命 28.32% 对占非致死 6.66%，建筑业高处坠落交叉格 2.286%（216/9,447）在可报告格中处于较高水平，与建筑业高致死负担的定位一致，但本文只量化报告口径构成，不推断致因。钟化雨等用对应分析刻画流程行业事故致因与事故等级、事故类型及行业的关联[20]，本文机制维度的报告口径致死份额梯度为事故等级差异提供了报告统计层面的描述证据，二者层次不同。李悦等指出统计口径与统计制度影响事故形势判断[18]，本文报告口径只覆盖 RIDDOR 门槛以上伤害，非致死低报约一半，解释时须与统计制度并置。可迁移的统计生产操作包括将行业与事故机制交叉表与最小计数门槛结合、把致命与非致死分表并置并明确覆盖人群差异，以及在报告口径构成之外用暴露率作同源对照。这些操作对应我国事故统计与工伤保险统计在行业分类、事故类型编码与报告口径上的衔接需求[18-20]，仅作统计制度参照，不引入中国数据。其中门槛最低且最可迁移的一步，是把致命与非致死分表并置并设最小计数门槛，供我国事故统计与工伤保险数据的交叉汇总衔接参考。

### 4.4 局限与边界

本文有六项局限。第一，RIDDOR 只覆盖达到报告门槛的伤害，非致死低报约一半，且行业间报告水平可能不同，报告口径致死份额不是个体条件死亡概率。第二，致命表含自雇者而非致死表只含雇员，shift-share 因此使用致命 workers 口径 F 与非致死 employees 口径 N，r_i=F_i/N_i 属混合口径，不能解释为同一人群的致死概率。雇员口径敏感性下总致死份额 0.141%，机制层与行业层负担错位指数 62.48 与 37.80 个百分点，方向稳健，但无法完整校正自雇集中行业的分子分母不一致，也未按雇员口径重构分解。shift-share 三项分项为算术分解，不是因果或行为效应。第三，非致死表排除铁路、海上作业与 2024/25 年起的 ONR 管辖场所，致命表运输仓储行业含铁路致命。第四，2015/16 年起 Q 部门死亡口径变化，2019/20 至 2021/22 年受疫情影响，2020/21 与 2021/22 年就业分母含临时离岗者，2025/26p 为临时值。第五，机制层没有暴露工时或就业分母，高致死份额机制计数小，溺亡与窒息 41 例、爆炸 30 例，其 Wilson 区间较宽，本文不对机制排序作精确统计检验。第六，研究为描述性生态分析，无个体数据，不识别因果效应，不估计个体风险。

## 5 结论

1）2014/15 至 2024/25 年英国 RIDDOR 报告工伤的报告口径致死份额为 0.207%（95% CI 0.197 至 0.218），机制层与行业层负担错位指数分别为 64.92 与 47.16 个百分点，按伤害总量排序与按致死负担排序不是同一张表。

2）机制致死份额层级以溺亡与窒息、爆炸、挤压、电击居前，高处坠落虽为死亡人数最多机制但致死份额只排第七。行业上建筑业与农业占致命份额显著高于其占非致死份额，卫生与社会工作相反。

3）2014/15 至 2024/25 年致命净降 14 人，来自非致死计数效应 -33.24 人、致死比效应 +29.23 人与交互 -9.99 人的反向抵消，同期致死份额上升。在报告口径内，监测提示宜同时并置致命负担与非致死负担，高致死份额的小计数机制需多年合并观察，结论外推应以统计制度与低报边界为前提。

## 声明

**伦理审批与知情同意：** 本文使用 HSE 公开汇总统计数据，不涉及人体受试者、个体可识别信息或需要伦理审批的研究，知情同意不适用。

**数据与代码可用性：** RIDKIND 与 RIDIND 原始汇总数据为 HSE 公开数据，可从文献 [2-3] 所列网址下载。分析脚本、派生数据表、补充表、图件与质量评估记录见公开仓库 https://github.com/wangchengxuanjunhui/hse-riddor-fatal-burden-mismatch 。

**利益冲突：** 作者声明无利益冲突。

**基金：** 本文未获专项资助。

**作者贡献：** 作者独立完成研究设计、数据整理、统计分析、图表制作与论文撰写。

**人工智能使用披露：** 作者使用生成式人工智能工具辅助语言润色与格式检查，未用于数据提取、统计分析与结果解释，作者对全文内容负责。

## 参考文献

[1] WACLAWSKI E. Disease reporting after the Reporting of Injuries, Diseases, and Dangerous Occurrence Regulations (1995) (RIDDOR) is revised[J]. Occupational Medicine, 2013, 63(3): 168-169. DOI:10.1093/occmed/kqs220.

[2] HEALTH AND SAFETY EXECUTIVE. Reported injuries: kind of accident and industry (RIDKIND)[DB/OL]. (2026-11-19)[2026-12-26]. https://www.hse.gov.uk/statistics/assets/docs/ridkind.xlsx.

[3] HEALTH AND SAFETY EXECUTIVE. Reported injuries: incidence rates (RIDIND)[DB/OL]. (2026-11-19)[2026-12-26]. https://www.hse.gov.uk/statistics/assets/docs/ridind.xlsx.

[4] CHARTRES A, OULTRAM J W H, ROYDEN A, et al. Human fatalities associated with livestock in Great Britain (2010–2023)[J]. Public Health, 2025, 248: 105965. DOI:10.1016/j.puhe.2025.105965.

[5] WIN K N, TRIVEDI A, LAI A S. Workplace fatalities in Brunei Darussalam[J]. Industrial Health, 2018, 56(6): 566-571. DOI:10.2486/indhealth.2018-0053.

[6] WINGE S, ALBRECHTSEN E. Accident types and barrier failures in the construction industry[J]. Safety Science, 2018, 105: 158-166. DOI:10.1016/j.ssci.2018.02.006.

[7] HAWKINS D, CHAVARRIA A L. Fatal injuries in the health care and social assistance industry, Census of Fatal Occupational Injuries, 2011 to 2019[J]. Journal of Occupational & Environmental Medicine, 2022, 65(2): 167-171. DOI:10.1097/jom.0000000000002708.

[8] NAZARIHAGHIGHIPASHAKI M, MOEN B E, BRÅTVEIT M. Fatal occupational injuries in fishing, farming and forestry 2010–2015[J]. Occupational Medicine, 2024, 74(7): 523-529. DOI:10.1093/occmed/kqae073.

[9] RODRÍGUEZ-ACOSTA R L, BYLER C G, PRATT S G. Fatal work-related motor vehicle crashes in the United States, 2011–2014: analysis of matched data from the Census of Fatal Occupational Injuries and the Fatality Analysis Reporting System[J]. Journal of Safety Research, 2025, 93: 354-364. DOI:10.1016/j.jsr.2025.03.009.

[10] SOLOMON C, POOLE J, PALMER K T, et al. Non-fatal occupational injuries in British agriculture[J]. Occupational and Environmental Medicine, 2006, 64(3): 150-154. DOI:10.1136/oem.2005.024265.

[11] PEATIE J S, HAROGLU H, UMAR T. Barriers to achieving satisfactory dropped objects safety performance in the UK construction sector[J]. Heliyon, 2024, 10(17): e37413. DOI:10.1016/j.heliyon.2024.e37413.

[12] JABBOUR R, TURNER S, HUSSEY L, et al. Workplace injury data reported by occupational physicians and general practitioners[J]. Occupational Medicine, 2015, 65(4): 296-302. DOI:10.1093/occmed/kqv014.

[13] EVANS A W. Fatal accidents at railway level crossings in Great Britain 1946–2009[J]. Accident Analysis & Prevention, 2011, 43(5): 1837-1845. DOI:10.1016/j.aap.2011.04.019.

[14] PHILIPSEN N J. Compensation for industrial accidents and incentives for prevention: a theoretical and empirical perspective[J]. European Journal of Law and Economics, 2009, 28(2): 163-183. DOI:10.1007/s10657-009-9103-0.

[15] KYUNG M, LEE S J, DANCU C, et al. Underreporting of workers' injuries or illnesses and contributing factors: a systematic review[J]. BMC Public Health, 2023, 23(1): 558. DOI:10.1186/s12889-023-15487-0.

[16] DODOO J E, AL-SAMARRAIE H. A systematic review of factors leading to occupational injuries and fatalities[J]. Journal of Public Health, 2021, 31(1): 99-113. DOI:10.1007/s10389-020-01427-4.

[17] LILLEY R, DAVIE G, MCNOE B, et al. Impact of legislative reform on worker fatalities in New Zealand workplaces: a 30-year retrospective population-level analysis[J]. Occupational and Environmental Medicine, 2022, 79(9): 602-609. DOI:10.1136/oemed-2021-108054.

[18] 李悦, 吴吉东, 周扬. 1978—2018年中国事故灾难死亡人口时空分布特征[J]. 安全与环境工程, 2021, 28(5): 43-50. DOI:10.13578/j.cnki.issn.1671-1556.20201166.
LI Yue, WU Jidong, ZHOU Yang. Spatiotemporal distribution of fatalities from accidents and disasters in China from 1978 to 2018[J]. Safety and Environmental Engineering, 2021, 28(5): 43-50. DOI:10.13578/j.cnki.issn.1671-1556.20201166.

[19] 晋良海, 王抒情, 邵波, 等. 建筑工程施工安全生产事故致因的共现特征分析[J]. 安全与环境工程, 2024, 31(6): 26-34. DOI:10.13578/j.cnki.issn.1671-1556.20221671.
JIN Lianghai, WANG Shuqing, SHAO Bo, et al. Co-occurrence characteristics of causes of construction safety accidents[J]. Safety and Environmental Engineering, 2024, 31(6): 26-34. DOI:10.13578/j.cnki.issn.1671-1556.20221671.

[20] 钟化雨, 张伟, 师玉栋, 等. 流程行业安全事故致因对应分析及监控策略[J]. 安全与环境工程, 2024, 31(1): 9-16. DOI:10.13578/j.cnki.issn.1671-1556.20230427.
ZHONG Huayu, ZHANG Wei, SHI Yudong, et al. Correspondence analysis of accident causes in the process industry and monitoring strategies[J]. Safety and Environmental Engineering, 2024, 31(1): 9-16. DOI:10.13578/j.cnki.issn.1671-1556.20230427.

[21] EUROSTAT. Accidents at work: self-reported work-related accidents in the last 12 months (hsw_ac1)[DB/OL]. (2024-01-03)[2026-12-26]. https://ec.europa.eu/eurostat/databrowser/view/hsw_ac1/default/table.

[22] VON ELM E, ALTMAN D G, EGGER M, et al. The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies[J]. The Lancet, 2007, 370(9596): 1453-1457. DOI:10.1016/S0140-6736(07)61602-X.

## 图注

**图1** 16类事故机制的报告口径致死份额与负担错位差。机制顺序与表 1 一致，按致命人数降序排列。（a）致死份额（对数刻度，误差线为 Wilson 95% 区间）。（b）占致命份额与占非致死份额的错位差（百分点）。数据来源：Figure1_source.csv。

**Figure 1** Reported fatal share and burden mismatch across 16 accident mechanisms. Mechanisms are ordered as in Table 1 by descending fatal count. (a) Fatal share on log scale with Wilson 95% confidence intervals. (b) Mismatch between fatal and non-fatal shares in percentage points. Source data: Figure1_source.csv.

**图2** 14个SIC主行业占致命份额与占非致死份额的错位。每个点为1个行业，虚线为相等线，点偏离虚线越远错位越大。数据来源：Figure2_source.csv。

**Figure 2** Mismatch between fatal and non-fatal shares across 14 SIC sections. Each point is one section, the dashed line is the equality line, and distance from the line indicates the magnitude of mismatch. Source data: Figure2_source.csv.

**图3** 2014/15至2024/25年致命与非致死报告数、报告口径致死份额及致命变化的shift-share分解。数据来源：Figure3_source.csv。

**Figure 3** Annual fatal and non-fatal reported counts, reported fatal share, and the shift-share decomposition of the change in fatal injuries, 2014/15–2024/25. Source data: Figure3_source.csv.

## 补充材料

- 补充表 S1：12 个年度汇总（含 2025/26p）
- 补充表 S2：14 个行业乘 16 类机制的 224 个交叉格与合并展示表
- 补充表 S3：STROBE 报告清单
- 补充表 S4：雇员口径、含 2025/26p 与剔除疫情年敏感性完整结果
