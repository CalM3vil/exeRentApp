"""数据初始化：生成房源数据 houses.json 并写入 ChromaDB 向量库。

用法：python init_data.py
- 配置了 DEEPSEEK_API_KEY 时，用 LLM 生成 20-30 条房源（更有"AI 生成"效果）；
- 未配置时，使用内置的 24 条示例数据（离线可运行）。

向量入库用 embeddings.get_embedding()，与查询端保持一致。
"""

import json
import os
from pathlib import Path

import chromadb
from dotenv import load_dotenv

import embeddings

BASE_DIR = Path(__file__).resolve().parent
HOUSES_PATH = BASE_DIR / "houses.json"
CHROMA_DIR = BASE_DIR / "chroma_db"
COLLECTION_NAME = "houses"

CATEGORIES = ["合租", "独卫主卧", "整租1居", "整租2-3居", "小客厅", "大客厅", "短租", "押金0首付"]
REGIONS = ["天河区", "海珠区", "越秀区", "白云区", "番禺区", "黄埔区", "荔湾区", "增城区"]
LANDMARKS = ["珠江新城", "体育西", "客村", "琶洲", "岗顶", "车陂", "赤岗", "员村",
             "江南西", "西门口", "嘉禾望岗", "汉溪长隆", "科学城", "知识城", "陈家祠", "三溪"]


def mock_houses() -> list[dict]:
    """内置 24 条示例房源（离线回退用）。"""
    data = [
        dict(id="H001", title="珠江新城旁南向精装两居，拎包入住", region="天河区", landmark="珠江新城",
             category="整租2-3居", type="整租", price=6800, area_sqm=89, bedrooms=2, living_room=1,
             bathrooms=1, floor="18/30层", orientation="南向", deposit="押一付三", rent_term="长租",
             tags=["近地铁", "精装", "拎包入住", "朝南"], facilities=["空调", "冰箱", "洗衣机", "燃气", "电梯", "门禁"],
             description="珠江新城商圈辐射，步行8分钟到地铁5号线珠江新城站，周边高德置地、花城汇，适合白领整租。",
             image="/static/images/house1.jpg"),
        dict(id="H002", title="体育西地铁口独卫主卧，随时入住", region="天河区", landmark="体育西",
             category="独卫主卧", type="合租", price=2600, area_sqm=22, bedrooms=0, living_room=0,
             bathrooms=1, floor="8/16层", orientation="东南", deposit="押一付一", rent_term="长租",
             tags=["近地铁", "独卫", "限女生"], facilities=["空调", "洗衣机", "宽带", "门禁"],
             description="体育西商圈核心，独立卫浴主卧，拎包入住，室友均为上班族，安静好相处。",
             image="/static/images/house2.jpg"),
        dict(id="H003", title="琶洲CBD对面一居室，全新家私家电", region="海珠区", landmark="琶洲",
             category="整租1居", type="整租", price=4200, area_sqm=45, bedrooms=1, living_room=1,
             bathrooms=1, floor="12/25层", orientation="西向", deposit="押一付一", rent_term="长租",
             tags=["近地铁", "全新装修", "CBD"], facilities=["空调", "冰箱", "洗衣机", "电梯", "智能门锁"],
             description="琶洲会展商圈，全新精装一居，智能门锁，楼下就是地铁8号线琶洲站，通勤便利。",
             image="/static/images/house3.jpg"),
        dict(id="H004", title="客村地铁站旁合租次卧，租金实惠", region="海珠区", landmark="客村",
             category="合租", type="合租", price=1500, area_sqm=15, bedrooms=0, living_room=0,
             bathrooms=1, floor="5/9层", orientation="北向", deposit="押一付一", rent_term="长租",
             tags=["近地铁", "实惠", "男生可"], facilities=["空调", "洗衣机", "宽带", "热水器"],
             description="客村地铁口3号线，三室合租次卧，月租1500包物业，适合刚毕业的小年轻。",
             image="/static/images/house4.jpg"),
        dict(id="H005", title="岗顶大客厅带阳台整租，通透采光好", region="天河区", landmark="岗顶",
             category="大客厅", type="整租", price=5500, area_sqm=78, bedrooms=2, living_room=1,
             bathrooms=1, floor="10/18层", orientation="南北通", deposit="押二付一", rent_term="长租",
             tags=["南北通", "大客厅", "带阳台"], facilities=["空调", "冰箱", "洗衣机", "阳台", "电梯"],
             description="岗顶商圈大客厅两房，南北通透，客厅带阳台，光线极佳，楼下美食街夜宵多。",
             image="/static/images/house5.jpg"),
        dict(id="H006", title="车陂小客厅单间，短租一个月起", region="天河区", landmark="车陂",
             category="小客厅", type="整租", price=3200, area_sqm=52, bedrooms=1, living_room=0,
             bathrooms=1, floor="6/12层", orientation="南向", deposit="押一付一", rent_term="短租",
             tags=["短租", "近地铁", "拎包入住"], facilities=["空调", "冰箱", "洗衣机", "宽带"],
             description="车陂地铁5号线，精致小客厅单间，支持一个月起短租，随租随走，灵活便捷。",
             image="/static/images/house6.jpg"),
        dict(id="H007", title="汉溪长隆两房家庭房，押金0首付", region="番禺区", landmark="汉溪长隆",
             category="押金0首付", type="整租", price=3900, area_sqm=85, bedrooms=2, living_room=1,
             bathrooms=1, floor="15/32层", orientation="东南", deposit="0首付", rent_term="长租",
             tags=["押金0首付", "家庭房", "近长隆"], facilities=["空调", "冰箱", "洗衣机", "燃气", "电梯", "儿童区"],
             description="番禺汉溪长隆板块两房，0押金首付降低入住门槛，楼下有大型商超，适合家庭入住。",
             image="/static/images/house7.jpg"),
        dict(id="H008", title="科学城Loft复式两居，企业员工优选", region="黄埔区", landmark="科学城",
             category="整租2-3居", type="整租", price=4800, area_sqm=60, bedrooms=2, living_room=1,
             bathrooms=2, floor="L2/15层", orientation="南向", deposit="押一付一", rent_term="长租",
             tags=["Loft", "复式", "企业优选"], facilities=["空调", "冰箱", "洗衣机", "智能门锁", "电梯"],
             description="科学城核心区复式Loft，上下两层两卫，园区白领聚集，通勤与生活配套齐全。",
             image="/static/images/house8.jpg"),
        dict(id="H009", title="陈家祠附近独卫主卧，次新小区", region="荔湾区", landmark="陈家祠",
             category="独卫主卧", type="合租", price=2300, area_sqm=20, bedrooms=0, living_room=0,
             bathrooms=1, floor="3/11层", orientation="东南", deposit="押一付一", rent_term="长租",
             tags=["独卫", "近地铁", "次新小区"], facilities=["空调", "洗衣机", "宽带", "电梯"],
             description="荔湾陈家祠次新小区，主卧带独立卫生间，靠1号线，通勤陈家祠一带很方便。",
             image="/static/images/house9.jpg"),
        dict(id="H010", title="江南西一居小户型，烟火气十足", region="海珠区", landmark="江南西",
             category="整租1居", type="整租", price=3600, area_sqm=38, bedrooms=1, living_room=0,
             bathrooms=1, floor="7/14层", orientation="南向", deposit="押一付二", rent_term="长租",
             tags=["烟火气", "近地铁", "一居"], facilities=["空调", "冰箱", "洗衣机", "热水器"],
             description="江南西步行街旁，生活气息浓，一居室小户型，周边茶餐厅、市集一应俱全。",
             image="/static/images/house10.jpg"),
        dict(id="H011", title="嘉禾望岗合租次卧，双地铁换乘", region="白云区", landmark="嘉禾望岗",
             category="合租", type="合租", price=1200, area_sqm=14, bedrooms=0, living_room=0,
             bathrooms=1, floor="4/8层", orientation="西向", deposit="押一付一", rent_term="长租",
             tags=["双地铁", "实惠", "男生可"], facilities=["空调", "洗衣机", "宽带", "热水器"],
             description="白云嘉禾望岗双地铁枢纽，合租次卧低价出租，适合预算有限的上班族。",
             image="/static/images/house11.jpg"),
        dict(id="H012", title="知识城三房大户型，大客厅花园小区", region="黄埔区", landmark="知识城",
             category="大客厅", type="整租", price=5200, area_sqm=118, bedrooms=3, living_room=1,
             bathrooms=2, floor="9/22层", orientation="南北通", deposit="押二付一", rent_term="长租",
             tags=["大户型", "花园小区", "大客厅"], facilities=["空调", "冰箱", "洗衣机", "燃气", "电梯", "车位"],
             description="知识城三房大户型，宽敞大客厅可放家庭影院，花园式小区，环境宜居。",
             image="/static/images/house12.jpg"),
        dict(id="H013", title="赤岗小客厅整租，可短租可长住", region="海珠区", landmark="赤岗",
             category="小客厅", type="整租", price=3000, area_sqm=48, bedrooms=1, living_room=0,
             bathrooms=1, floor="11/19层", orientation="东向", deposit="押一付一", rent_term="短租",
             tags=["可短租", "近地铁", "通透"], facilities=["空调", "冰箱", "洗衣机", "电梯"],
             description="赤岗小客厅单间，朝东通透，短租长住皆可，靠8号线赤岗站，出行方便。",
             image="/static/images/house13.jpg"),
        dict(id="H014", title="三溪地铁口整租一居，0押金首付", region="天河区", landmark="三溪",
             category="押金0首付", type="整租", price=3500, area_sqm=42, bedrooms=1, living_room=1,
             bathrooms=1, floor="16/26层", orientation="南向", deposit="0首付", rent_term="长租",
             tags=["押金0首付", "近地铁", "新装修"], facilities=["空调", "冰箱", "洗衣机", "智能门锁", "电梯"],
             description="天河三溪地铁口一居，0押金首付降低门槛，全新装修带智能门锁，租住无忧。",
             image="/static/images/house14.jpg"),
        dict(id="H015", title="员村两居阳台大房，合租整租皆可", region="天河区", landmark="员村",
             category="整租2-3居", type="整租", price=5000, area_sqm=92, bedrooms=2, living_room=1,
             bathrooms=1, floor="13/21层", orientation="南北通", deposit="押一付二", rent_term="长租",
             tags=["带阳台", "南北通", "近地铁"], facilities=["空调", "冰箱", "洗衣机", "阳台", "电梯", "燃气"],
             description="员村板块两居大阳台房，南北通透，靠近5号线员村站，白领整租优选。",
             image="/static/images/house15.jpg"),
        dict(id="H016", title="西门口合租主卧，独卫大空间", region="越秀区", landmark="西门口",
             category="独卫主卧", type="合租", price=2500, area_sqm=24, bedrooms=0, living_room=0,
             bathrooms=1, floor="6/10层", orientation="南向", deposit="押一付一", rent_term="长租",
             tags=["独卫", "老城区", "近地铁"], facilities=["空调", "洗衣机", "宽带", "热水器"],
             description="越秀老城区西门口，主卧独卫空间大，1号线直达，生活配套传统又齐全。",
             image="/static/images/house16.jpg"),
        dict(id="H017", title="番禺广场精装一居，短租灵活", region="番禺区", landmark="汉溪长隆",
             category="短租", type="整租", price=2800, area_sqm=40, bedrooms=1, living_room=0,
             bathrooms=1, floor="8/17层", orientation="东向", deposit="押一付一", rent_term="短租",
             tags=["短租", "精装", "灵活"], facilities=["空调", "冰箱", "洗衣机", "宽带", "电梯"],
             description="番禺精装一居，支持1-3个月短租，拎包入住，适合过渡期租客。",
             image="/static/images/house17.jpg"),
        dict(id="H018", title="增城三房带大客厅，家庭租住优选", region="增城区", landmark="三溪",
             category="大客厅", type="整租", price=3800, area_sqm=110, bedrooms=3, living_room=1,
             bathrooms=2, floor="5/15层", orientation="南向", deposit="押一付一", rent_term="长租",
             tags=["大客厅", "家庭租住", "便宜"], facilities=["空调", "冰箱", "洗衣机", "燃气", "车位"],
             description="增城低总价三房，超大客厅适合家庭聚会，租金实惠，空间阔绰。",
             image="/static/images/house18.jpg"),
        dict(id="H019", title="车陂南整租两居，首月租金5折", region="天河区", landmark="车陂",
             category="押金0首付", type="整租", price=4100, area_sqm=80, bedrooms=2, living_room=1,
             bathrooms=1, floor="14/28层", orientation="东南", deposit="0首付", rent_term="长租",
             tags=["押金0首付", "首月优惠", "近地铁"], facilities=["空调", "冰箱", "洗衣机", "燃气", "电梯"],
             description="车陂南两居，0押金首付外加首月租金优惠，性价比高，抓紧预订。",
             image="/static/images/house19.jpg"),
        dict(id="H020", title="体育中心整租1居，高端公寓", region="天河区", landmark="体育西",
             category="整租1居", type="整租", price=6200, area_sqm=55, bedrooms=1, living_room=1,
             bathrooms=1, floor="22/32层", orientation="南向", deposit="押一付三", rent_term="长租",
             tags=["高端公寓", "近地铁", "品质"], facilities=["空调", "冰箱", "洗衣机", "烘干机", "电梯", "健身房"],
             description="体育中心高端服务公寓，带烘干机与健身房，商务精英品质之选。",
             image="/static/images/house20.jpg"),
        dict(id="H021", title="珠江新城合租次卧，室友高知圈层", region="天河区", landmark="珠江新城",
             category="合租", type="合租", price=2000, area_sqm=16, bedrooms=0, living_room=0,
             bathrooms=1, floor="20/33层", orientation="西向", deposit="押一付一", rent_term="长租",
             tags=["近地铁", "高知圈", "限女生"], facilities=["空调", "洗衣机", "宽带", "电梯", "门禁"],
             description="珠江新城合租次卧，室友均为高知上班族，楼层高视野好，通勤极便利。",
             image="/static/images/house21.jpg"),
        dict(id="H022", title="白云山脚下独卫主卧，空气清新", region="白云区", landmark="嘉禾望岗",
             category="独卫主卧", type="合租", price=2400, area_sqm=23, bedrooms=0, living_room=0,
             bathrooms=1, floor="2/7层", orientation="南向", deposit="押一付一", rent_term="长租",
             tags=["独卫", "环境好", "安静"], facilities=["空调", "洗衣机", "宽带", "热水器"],
             description="白云山脚别墅小区主卧独卫，环境安静空气好，适合喜欢安静的朋友。",
             image="/static/images/house22.jpg"),
        dict(id="H023", title="黄埔临港经济区一居，短租灵活", region="黄埔区", landmark="科学城",
             category="短租", type="整租", price=3300, area_sqm=45, bedrooms=1, living_room=1,
             bathrooms=1, floor="17/26层", orientation="东向", deposit="押一付一", rent_term="短租",
             tags=["短租", "近地铁", "新小区"], facilities=["空调", "冰箱", "洗衣机", "智能门锁", "电梯"],
             description="临港经济区新小区一居，短租灵活，配套齐全，适合商务短住。",
             image="/static/images/house23.jpg"),
        dict(id="H024", title="知识城合租小客厅，性价比之王", region="黄埔区", landmark="知识城",
             category="小客厅", type="合租", price=1600, area_sqm=18, bedrooms=0, living_room=0,
             bathrooms=1, floor="10/20层", orientation="北向", deposit="押一付一", rent_term="长租",
             tags=["性价比", "近地铁", "安静"], facilities=["空调", "洗衣机", "宽带", "电梯"],
             description="知识城合租小客厅，空间利用率高，月租1600性价比之王，适合精打细算的你。",
             image="/static/images/house24.jpg"),
    ]
    return data


def _parse_llm_json(content: str) -> list[dict]:
    """从 LLM 输出中解析 JSON 数组（容忍 ```json 代码块包裹）。"""
    text = content.strip()
    if "```" in text:
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
    text = text.strip()
    start = text.find("[")
    end = text.rfind("]")
    if start == -1 or end == -1:
        raise ValueError("LLM 输出中没有 JSON 数组")
    arr = json.loads(text[start:end + 1])
    if not isinstance(arr, list):
        raise ValueError("LLM 输出的 JSON 不是数组")
    return arr


def generate_with_llm() -> list[dict]:
    """调用 DeepSeek 生成 24 条房源数据。"""
    from llm import make_client

    client, model = make_client()
    prompt = f"""你是广州房源数据专员。请生成一个 JSON 数组，包含 24 条面向租客的房源记录。
字段要求：id("H001"递增)、title(中文标题)、region(广州某区)、landmark(地铁站/商圈)、
category(取以下之一:{"/".join(CATEGORIES)})、type(整租或合租)、price(元/月整数)、
area_sqm、bedrooms、living_room、bathrooms、floor、orientation、deposit、rent_term、
tags(中文标签数组)、facilities(家电/配套数组)、description(一句话描述)、
image("/static/images/houseN.jpg")。
要求：category 覆盖全部 8 类，价格与广州真实行情接近，语言简体中文。
只输出 JSON 数组，不要任何多余文字。"""
    resp = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "你只输出合法 JSON。"},
            {"role": "user", "content": prompt},
        ],
        temperature=0.8,
        response_format={"type": "json_object"},
    )
    content = resp.choices[0].message.content
    arr = _parse_llm_json(content)
    for i, item in enumerate(arr, start=1):
        item.setdefault("id", f"H{i:03d}")
        item.setdefault("image", f"/static/images/house{arr.index(item) + 1}.jpg")
    return arr


def build_documents(houses: list[dict]) -> tuple[list[str], list[dict], list[str]]:
    """构造 ChromaDB 的 documents / metadatas / ids。"""
    ids, metadatas, documents = [], [], []
    for h in houses:
        doc = (
            f"房源：{h.get('title', '')}。区域：{h.get('region', '')}，"
            f"靠近{h.get('landmark', '')}。类型：{h.get('type', '')}，"
            f"分类：{h.get('category', '')}。月租金：{h.get('price', '')}元。"
            f"面积：{h.get('area_sqm', '')}㎡，户型：{h.get('bedrooms', '')}室{h.get('living_room', '')}厅。"
            f"朝向：{h.get('orientation', '')}。租期：{h.get('rent_term', '')}。"
            f"标签：{'、'.join(h.get('tags', []))}。配套：{'、'.join(h.get('facilities', []))}。"
            f"描述：{h.get('description', '')}"
        )
        ids.append(h["id"])
        metadatas.append({
            "id": h["id"],
            "title": h["title"],
            "region": h.get("region", ""),
            "category": h.get("category", ""),
            "price": int(h.get("price", 0)),
        })
        documents.append(doc)
    return ids, metadatas, documents


def main() -> None:
    load_dotenv()

    key = os.getenv("DEEPSEEK_API_KEY")
    if key:
        print(">>> 使用 DeepSeek LLM 生成房源数据 ...")
        houses = generate_with_llm()
    else:
        print(">>> 未配置 DEEPSEEK_API_KEY，使用内置示例数据 ...")
        houses = mock_houses()

    houses.sort(key=lambda h: h["id"])
    HOUSES_PATH.write_text(
        json.dumps(houses, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f">>> 已写入 {HOUSES_PATH}（{len(houses)} 条）")

    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    collection = client.get_or_create_collection(
        COLLECTION_NAME, metadata={"hnsw:space": "cosine"}
    )
    ids, metadatas, documents = build_documents(houses)
    vecs = [embeddings.get_embedding(d) for d in documents]

    existing = set(collection.get(include=[])["ids"])
    add_ids = [i for i in ids if i not in existing]
    if add_ids:
        idx = {iid: k for k, iid in enumerate(ids)}
        collection.add(
            ids=add_ids,
            documents=[documents[idx[i]] for i in add_ids],
            metadatas=[metadatas[idx[i]] for i in add_ids],
            embeddings=[vecs[idx[i]] for i in add_ids],
        )
    print(f">>> ChromaDB 向量入库完成，集合内共 {collection.count()} 条")


if __name__ == "__main__":
    main()
