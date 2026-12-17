"""Explicit mainland jurisdiction mapping for directory browsing, not routing."""
import re

# Stable ASCII slugs, Chinese short names, English names, full administrative names.
PROVINCES = {
    "beijing": ("北京", "Beijing", "北京市"), "tianjin": ("天津", "Tianjin", "天津市"),
    "hebei": ("河北", "Hebei", "河北省"), "shanxi": ("山西", "Shanxi", "山西省"),
    "inner-mongolia": ("内蒙古", "Inner Mongolia", "内蒙古自治区"),
    "liaoning": ("辽宁", "Liaoning", "辽宁省"), "jilin": ("吉林", "Jilin", "吉林省"),
    "heilongjiang": ("黑龙江", "Heilongjiang", "黑龙江省"), "shanghai": ("上海", "Shanghai", "上海市"),
    "jiangsu": ("江苏", "Jiangsu", "江苏省"), "zhejiang": ("浙江", "Zhejiang", "浙江省"),
    "anhui": ("安徽", "Anhui", "安徽省"), "fujian": ("福建", "Fujian", "福建省"),
    "jiangxi": ("江西", "Jiangxi", "江西省"), "shandong": ("山东", "Shandong", "山东省"),
    "henan": ("河南", "Henan", "河南省"), "hubei": ("湖北", "Hubei", "湖北省"),
    "hunan": ("湖南", "Hunan", "湖南省"), "guangdong": ("广东", "Guangdong", "广东省"),
    "guangxi": ("广西", "Guangxi", "广西壮族自治区"), "hainan": ("海南", "Hainan", "海南省"),
    "chongqing": ("重庆", "Chongqing", "重庆市"), "sichuan": ("四川", "Sichuan", "四川省"),
    "guizhou": ("贵州", "Guizhou", "贵州省"), "yunnan": ("云南", "Yunnan", "云南省"),
    "tibet": ("西藏", "Tibet", "西藏自治区"), "shaanxi": ("陕西", "Shaanxi", "陕西省"),
    "gansu": ("甘肃", "Gansu", "甘肃省"), "qinghai": ("青海", "Qinghai", "青海省"),
    "ningxia": ("宁夏", "Ningxia", "宁夏回族自治区"), "xinjiang": ("新疆", "Xinjiang", "新疆维吾尔自治区"),
}
# Exact currently known catalog jurisdiction labels; unknowns are deliberately unassigned.
LOCAL = {f"{zh} / {en}": (key,) for key, (zh, en, _) in PROVINCES.items()}
LOCAL.update({
    "广西·河池 / Guangxi · Hechi": ("guangxi",), "广西·来宾 / Guangxi · Laibin": ("guangxi",),
    "广西·钦州 / Guangxi · Qinzhou": ("guangxi",), "广东·深圳 / Guangdong · Shenzhen": ("guangdong",),
    "深圳 / Shenzhen": ("guangdong",), "广东深圳 / Shenzhen, Guangdong": ("guangdong",),
    "汕头 / Shantou": ("guangdong",),
    "汕尾 / Shanwei": ("guangdong",),
    "潮州 / Chaozhou": ("guangdong",),
    "揭阳 / Jieyang": ("guangdong",),
    "广州 / Guangzhou": ("guangdong",), "深圳光明 / Guangming, Shenzhen": ("guangdong",),
    "广东茂名 / Maoming, Guangdong": ("guangdong",), "成都 / Chengdu": ("sichuan",),
    "四川成都 / Chengdu, Sichuan": ("sichuan",), "南京 / Nanjing": ("jiangsu",),
    "江苏南京 / Nanjing, Jiangsu": ("jiangsu",), "长沙 / Changsha": ("hunan",),
    "大连 / Dalian": ("liaoning",), "上海与北京 / Shanghai and Beijing": ("shanghai", "beijing"),
    "山东青岛 / Qingdao, Shandong": ("shandong",), "浙江宁波 / Ningbo, Zhejiang": ("zhejiang",),
    "湖北大冶 / Daye, Hubei": ("hubei",), "上海嘉定 / Jiading, Shanghai": ("shanghai",),
    "北京平谷 / Pinggu, Beijing": ("beijing",),
})
NATIONAL = {"全国 / Mainland China", "中国大陆 / Mainland China", "大陆 iOS / Mainland iOS", "全国答复；地方例子 / National response; local examples"}

def province_ids(row):
    return LOCAL.get(row["jurisdiction"], ())

def read_ledger(path):
    """Named records in the ledger refer to a specific batch, not all sources or care sites."""
    table = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        columns = [item.strip() for item in line.strip().strip("|").split("|")]
        if len(columns) != 3 or not re.fullmatch(r"[0-9]+", columns[1]):
            continue
        ids = LOCAL.get(columns[0], ())
        if len(ids) != 1 or ids[0] in table:
            raise ValueError("Unrecognized or duplicate coverage-ledger jurisdiction")
        table[ids[0]] = {"batch_named_records": int(columns[1]), "ledger_status": columns[2]}
    if set(table) != set(PROVINCES):
        raise ValueError("Coverage ledger must account for 31 mainland jurisdictions")
    return table

def export(rows, ledger):
    return {
        "scope": "Mainland China 31-jurisdiction research queue; not complete coverage, clinical endorsement, emergency routing or a hospital count.",
        "schema_version": 1,
        "provinces": [
            {"id": key, "name_zh": names[0], "name_en": names[1], "full_name_zh": names[2],
             "source_ids": [row["id"] for row in rows if key in province_ids(row)],
             **ledger[key], "coverage_status": "incomplete"}
            for key, names in PROVINCES.items()
        ],
        "national_scope_source_ids": [r["id"] for r in rows if r["jurisdiction"] in NATIONAL],
        "unassigned_or_other_scope_source_ids": [r["id"] for r in rows if not province_ids(r) and r["jurisdiction"] not in NATIONAL],
    }
