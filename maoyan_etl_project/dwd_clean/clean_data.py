import pandas as pd
import json

# ========== 1. 读取ODS原始脏数据（外层ods_raw文件夹） ==========
with open("../ods_raw/maoyan_top100.json", "r", encoding="utf-8") as f:
    raw_data = json.load(f)
df_ods = pd.DataFrame(raw_data)
print("原始数据条数：", len(df_ods))

# ========== 2. T层清洗转换逻辑 ==========
# 1. 根据电影名去重
df_dwd = df_ods.drop_duplicates(subset=["电影名"], keep="first")

# 2. 正则提取上映年份，新增衍生字段
df_dwd["上映年份"] = df_dwd["上映时间"].str.extract(r'(\d{4})')

# 3. 评分转为数值类型，方便后续统计筛选
df_dwd["评分"] = pd.to_numeric(df_dwd["评分"])

# 4. 过滤异常低分数据（低于8分无参考价值）
df_dwd = df_dwd[df_dwd["评分"] >= 8]

# 5. 主演空值填充
df_dwd["主演"] = df_dwd["主演"].fillna("未知主演")

# 6. 判断国内/海外影片，新增地区标签
def get_area(text):
    if "(" in text:
        area = text.split("(")[-1].replace(")", "")
        if area in ["中国", "中国香港", "中国台湾"]:
            return "国产"
        else:
            return "海外"
    return "国产"
df_dwd["影片地区"] = df_dwd["上映时间"].apply(get_area)

# ========== 3. 输出DWD层干净明细数据（输出到当前dwd_clean文件夹） ==========
df_dwd.to_csv("dwd_movie_clean.csv", index=False, encoding="utf-8-sig")
print("清洗完成，清洗后数据条数：", len(df_dwd))
print("清洗后文件已输出：dwd_movie_clean.csv")