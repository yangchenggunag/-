from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "lanmao_secret_20260702"

# 登录账号，密码统一123456789a，采用PBKDF2哈希加密不存明文
user_data = {
    "0001": generate_password_hash("123456789a"),
    "0002": generate_password_hash("123456789a"),
    "0003": generate_password_hash("123456789a")
}

# 模拟内存数据（本地调试使用，上线需替换SQLite持久化）
city_list = [
    {"city_id": 1, "city_name": "常州"}
]
order_list = [
    {
        "order_id": 1,
        "city_id": 1,
        "city_name": "常州",
        "platform": "闲鱼",
        "order_money": 90,
        "aunt_commission": 65,
        "customer_name": "杨先生",
        "customer_phone": "17315095039",
        "address": "常州市xx小区",
        "aunt_name": "花开富贵",
        "aunt_phone": "159000000",
        "customer_score": ""
    }
]
new_city_id = 2
new_order_id = 2

# -------------------------- 登录路由 --------------------------
@app.route("/", methods=["GET", "POST"])
def login():
    error = ""
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        if username not in user_data:
            error = "账号不存在"
        elif not check_password_hash(user_data[username], password):
            error = "密码错误"
        else:
            session["user"] = username
            return redirect(url_for("home"))
    return render_template("login.html", error=error)

# -------------------------- 首页路由 --------------------------
@app.route("/home")
def home():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("index.html", username=session["user"])

# -------------------------- 城市卡片页面 --------------------------
@app.route("/order_city")
def order_city():
    if "user" not in session:
        return redirect(url_for("login"))
    # 统计每个城市订单数量
    for city in city_list:
        city["order_count"] = len([o for o in order_list if o["city_id"] == city["city_id"]])
    return render_template("order_city.html", citys=city_list)

# 添加城市
@app.route("/add_city", methods=["POST"])
def add_city():
    global new_city_id
    if "user" not in session:
        return redirect(url_for("login"))
    city_name = request.form.get("city_name")
    if city_name and not any(c["city_name"] == city_name for c in city_list):
        city_list.append({"city_id": new_city_id, "city_name": city_name})
        new_city_id += 1
    return redirect(url_for("order_city"))

# 删除城市（存在订单则禁止删除）
@app.route("/delete_city/<int:cid>")
def delete_city(cid):
    global city_list
    if "user" not in session:
        return redirect(url_for("login"))
    has_order = any(o["city_id"] == cid for o in order_list)
    if not has_order:
        city_list = [c for c in city_list if c["city_id"] != cid]
    return redirect(url_for("order_city"))

# -------------------------- 单城市订单列表 --------------------------
@app.route("/city_order/<int:cid>")
def city_order(cid):
    if "user" not in session:
        return redirect(url_for("login"))
    city_orders = [o for o in order_list if o["city_id"] == cid]
    curr_city = next((c for c in city_list if c["city_id"] == cid), None)
    return render_template("city_order_list.html", orders=city_orders, city=curr_city, all_citys=city_list)

# 新增订单
@app.route("/add_order", methods=["POST"])
def add_order():
    global new_order_id
    if "user" not in session:
        return redirect(url_for("login"))
    city_id = int(request.form.get("city_id"))
    city_name = next(c["city_name"] for c in city_list if c["city_id"] == city_id)
    new_order = {
        "order_id": new_order_id,
        "city_id": city_id,
        "city_name": city_name,
        "platform": request.form.get("platform"),
        "order_money": request.form.get("order_money"),
        "aunt_commission": request.form.get("aunt_commission"),
        "customer_name": request.form.get("customer_name"),
        "customer_phone": request.form.get("customer_phone"),
        "address": request.form.get("address"),
        "aunt_name": request.form.get("aunt_name"),
        "aunt_phone": request.form.get("aunt_phone"),
        "customer_score": request.form.get("customer_score")
    }
    order_list.append(new_order)
    new_order_id += 1
    return redirect(url_for("city_order", cid=city_id))

# 删除订单（修复global顺序报错核心代码）
@app.route("/delete_order/<int:oid>")
def delete_order(oid):
    # global 声明放在函数最第一行，先声明再使用变量
    global order_list
    if "user" not in session:
        return redirect(url_for("login"))
    target_order = next(o for o in order_list if o["order_id"] == oid)
    cid = target_order["city_id"]
    order_list = [o for o in order_list if o["order_id"] != oid]
    return redirect(url_for("city_order", cid=cid))

# 跳转修改订单页面
@app.route("/edit_order/<int:oid>")
def edit_order(oid):
    if "user" not in session:
        return redirect(url_for("login"))
    edit_data = next(o for o in order_list if o["order_id"] == oid)
    return render_template("edit_order.html", order=edit_data, all_citys=city_list)

# 保存修改后的订单
@app.route("/save_order", methods=["POST"])
def save_order():
    if "user" not in session:
        return redirect(url_for("login"))
    order_id = int(request.form.get("order_id"))
    city_id = int(request.form.get("city_id"))
    city_name = next(c["city_name"] for c in city_list if c["city_id"] == city_id)
    for item in order_list:
        if item["order_id"] == order_id:
            item["city_id"] = city_id
            item["city_name"] = city_name
            item["platform"] = request.form.get("platform")
            item["order_money"] = request.form.get("order_money")
            item["aunt_commission"] = request.form.get("aunt_commission")
            item["customer_name"] = request.form.get("customer_name")
            item["customer_phone"] = request.form.get("customer_phone")
            item["address"] = request.form.get("address")
            item["aunt_name"] = request.form.get("aunt_name")
            item["aunt_phone"] = request.form.get("aunt_phone")
            item["customer_score"] = request.form.get("customer_score")
            break
    return redirect(url_for("city_order", cid=city_id))

# -------------------------- 全部订单总览 --------------------------
@app.route("/all_order")
def all_order():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("all_order.html", orders=order_list, citys=city_list)

# -------------------------- 数据可视化大屏路由 --------------------------
@app.route("/visual")
def visual():
    if "user" not in session:
        return redirect(url_for("login"))
    # 全局核心指标统计
    total_order = len(order_list)
    total_money = sum([int(o["order_money"]) for o in order_list])
    total_commission = sum([int(o["aunt_commission"]) for o in order_list])
    avg_price = round(total_money / total_order, 2) if total_order > 0 else 0

    # 各城市营收、订单、提成统计
    city_stat = []
    for city in city_list:
        ords = [o for o in order_list if o["city_id"] == city["city_id"]]
        cnt = len(ords)
        sales = sum(int(o["order_money"]) for o in ords)
        comm = sum(int(o["aunt_commission"]) for o in ords)
        city_stat.append({"city_name": city["city_name"], "order_count": cnt, "sales": sales, "commission": comm})

    # 下单渠道统计
    platform_dict = {}
    for o in order_list:
        p = o["platform"]
        if p not in platform_dict:
            platform_dict[p] = {"count": 0, "money": 0}
        platform_dict[p]["count"] += 1
        platform_dict[p]["money"] += int(o["order_money"])
    platform_list = [{"name": k, "order_num": v["count"], "sales": v["money"]} for k, v in platform_dict.items()]

    # 阿姨业绩提成排行榜
    aunt_dict = {}
    for o in order_list:
        name = o["aunt_name"]
        if name not in aunt_dict:
            aunt_dict[name] = {"order": 0, "commission": 0}
        aunt_dict[name]["order"] += 1
        aunt_dict[name]["commission"] += int(o["aunt_commission"])
    aunt_rank = sorted([{"name": k, "order_num": v["order"], "total_comm": v["commission"]} for k, v in aunt_dict.items()], key=lambda x: x["total_comm"], reverse=True)

    return render_template("visual.html",
                           total_order=total_order,
                           total_money=total_money,
                           total_commission=total_commission,
                           avg_price=avg_price,
                           city_stat=city_stat,
                           platform_list=platform_list,
                           aunt_rank=aunt_rank
                           )

# 退出登录
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)