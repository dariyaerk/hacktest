from textwrap import dedent

def make_seo_description(obj: dict) -> str:
    name = obj.get("name","")
    seg  = (obj.get("segment") or "").replace("_"," ")
    reg  = obj.get("region","")
    feats = []
    if (obj.get("photos_count") or 0) >= 5: feats.append("много качественных фото")
    if obj.get("website"): feats.append("официальный сайт")
    if obj.get("instagram"): feats.append("активный Instagram")
    feats_txt = " • ".join(feats[:4]) if feats else "удобное расположение"
    headline = f"**{name} — {seg} в регионе {reg}**"
    body = (f"{name} — объект категории {seg}, расположенный в регионе {reg}. "
            "Подходит гостям, которые ценят комфорт, атмосферу локации и быстрый доступ к активностям. "
            "Мы выделяем практичность размещения, визуальную привлекательность и простоту планирования отдыха.")
    perks = "- " + "\n- ".join([
        "Чистые и удобные условия проживания",
        "Быстрый контакт для бронирования (телефон/мессенджер)",
        "Фото и описание для быстрого решения",
        f"Особенности: {feats_txt}",
    ])
    return dedent(f"""{headline}

    {body}

    **Преимущества:**
    {perks}
    """)

def make_outreach(obj: dict) -> tuple[str,str]:
    name = obj.get("name","")
    seg  = (obj.get("segment") or "").replace("_"," ")
    reg  = obj.get("region","")
    demo = "https://mytravel.kz/demo"
    channel = "email" if obj.get("website") else ("instagram" if obj.get("instagram") else "whatsapp")
    msg = dedent(f"""Здравствуйте! Мы команда mytravel.kz.
Нашли ваш объект **{name}** ({seg}, {reg}) и подготовили демо-страницу с описанием и фото.
Гости ищут как раз такие места — хотим подключить вас на тестовый листинг.
Демо: {demo}
Если удобно, включим бесплатный тест на 14 дней. Готовы обсудить?""")
    return channel, msg
