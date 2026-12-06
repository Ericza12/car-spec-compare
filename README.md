# 汽车参数对比工具（car-spec-compare）

一个零依赖的 Python 3 命令行小工具：把 2 个或更多车型的参数 JSON 喂给它，生成一份 Markdown 对比表——数值项自动算差值、按参数方向判定优胜方（★ 标记），并自动总结差距最大的几项差异要点。写横评、选车对比时不用再手动列表格。

只用 Python 标准库，不需要 pip 安装任何东西。

## 快速开始

```bash
# 打印到终端
python3 car_compare.py data/su7-standard.json data/model3-rwd.json

# 写入文件
python3 car_compare.py data/su7-standard.json data/model3-rwd.json --output out.md

# 跑测试
python3 -m unittest discover -s tests
```

## JSON 格式

每个车型一个 JSON 文件：

```json
{
  "name": "车型名",
  "source": "数据来源说明",
  "specs": [
    {"key": "range", "label": "CLTC 续航", "value": 700, "unit": "km", "better": "higher"}
  ]
}
```

specs 每项字段：

| 字段 | 说明 |
| --- | --- |
| `key` | 参数英文标识，同一参数在各车型间保持一致 |
| `label` | 显示名（如「CLTC 续航」） |
| `value` | 数值 |
| `unit` | 单位（如 km、万元），可省略 |
| `better` | 判定方向：`higher` 越大越好 / `lower` 越小越好 / `none` 只列数值不判优胜（如长宽高） |

## 示例输出（节选）

`examples/su7-vs-model3.md` 是用仓库自带数据实际生成的完整输出，节选：

| 参数 | 小米 SU7 标准版（2024款） | 特斯拉 Model 3 后轮驱动版（2025款） |
| --- | --- | --- |
| 售价 | 21.59 万元 ★ | 23.55 万元 |
| 轴距 | 3000 mm ★ | 2875 mm |
| CLTC 续航 | 700 km ★ | 634 km |
| 零百加速 | 5.28 s ★ | 6.1 s |

差异要点（自动生成，按相对差距排序）：

- 小米 SU7 标准版（2024款）：电池容量多 11.1 kWh
- 小米 SU7 标准版（2024款）：峰值扭矩多 60 N·m
- 小米 SU7 标准版（2024款）：零百加速快 0.82 s
- 小米 SU7 标准版（2024款）：电机功率多 26 kW
- 小米 SU7 标准版（2024款）：CLTC 续航多 66 km

## 数据来源

- 小米 SU7 标准版（2024款）：IT之家 2024-03-28 发布报道、信达证券研报引小米汽车官方参数
- 特斯拉 Model 3 后轮驱动版（2025款）：车讯网 2025-03 车型配置盘点、易车购车指南（官方指导价口径）

## 免责说明

参数为公开资料整理，购车请以官方最新配置表为准。

## License

MIT License，详见 [LICENSE](LICENSE)。
