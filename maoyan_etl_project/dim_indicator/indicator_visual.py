import os
import pandas as pd
from pyecharts.charts import Bar, Pie
from pyecharts import options as opts

# 自动创建图表输出文件夹
chart_path = "../chart_output"
if not os.path.exists(chart_path):
    os.makedirs(chart_path)

# 读取上一层dwd_clean清洗好的明细数据
df_dwd = pd.read_csv("../dwd_clean/dwd_movie_clean.csv", encoding="utf-8-sig")

# ========== 1. 多维聚合，生成指标层dim数据 ==========
# 1.1 按上映年份聚合：影片数量、平均评分（保留2位小数）
year_agg = df_dwd.groupby("上映年份").agg(
    影片数量=("电影名", "count"),
    平均评分=("评分", "mean")
).reset_index()

# 平均分保留两位小数
year_agg["平均评分"] = year_agg["平均评分"].round(2)

# 1.2 按国产/海外聚合统计
area_agg = df_dwd.groupby("影片地区")["电影名"].count().reset_index(name="影片数量")

# 保存聚合指标到dim_movie_indicator.csv（指标层文件）
year_agg.to_csv("dim_movie_indicator.csv", index=False, encoding="utf-8-sig")
print("指标聚合完成，输出dim_movie_indicator.csv")

# ========== 2. 可视化绘图（L层数据落地） ==========
# 柱状图：各年份电影数量&平均分
bar = (
    Bar(init_opts=opts.InitOpts(width="1200px", height="600px"))
    .add_xaxis(year_agg["上映年份"].tolist())
    .add_yaxis("影片数量", year_agg["影片数量"].tolist())
    .add_yaxis("平均评分", year_agg["平均评分"].tolist())
    .set_global_opts(
        title_opts=opts.TitleOpts(title="各年份电影数量与平均评分"),
        xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=45))
    )
)
bar.render("../chart_output/年份电影统计柱状图.html")

# 饼图：国产/海外影片占比
pie = (
    Pie()
    .add("", [list(z) for z in zip(area_agg["影片地区"], area_agg["影片数量"])])
    .set_global_opts(title_opts=opts.TitleOpts(title="国产/海外影片占比"))
    .set_series_opts(label_opts=opts.LabelOpts(formatter="{b}: {c}部"))
)
pie.render("../chart_output/影片地区分布饼图.html")

print("可视化图表已生成至chart_output文件夹")