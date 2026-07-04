from datetime import datetime

def format_tour_text(tour: dict) -> str:
    """Превращает raw dict из API в красивый HTML текст"""
    # Парсим дату
    date_obj = datetime.strptime(tour['nextStartDate'], "%Y-%m-%dT%H:%M:%S.%fZ")
    formatted_date = date_obj.strftime("%d.%m.%Y")

    # Форматируем цену с пробелами между тысячами
    formatted_price = f"{tour['minPrice']:,}".replace(",", " ")

    hot_prefix = "🔥 " if tour.get('isHot') else ""

    text = (
        f"{hot_prefix}<b>{tour['title']}</b> [<i>{tour['category']['title']}</i>]\n\n"
        f"📝 <b>Описание:</b> {tour['description']}\n"
        f"📍 <b>Локация:</b> {tour['hotelLocation']}\n"
        f"📅 <b>Старт:</b> {formatted_date} ({tour['durationDays']} дней)\n"
        f"⭐️ <b>Рейтинг:</b> {tour['rating']} ({tour['ratingCount']} отз.)\n\n"
        f"💳 <b>Стоимость от:</b> {formatted_price} ₽"
    )
    return text