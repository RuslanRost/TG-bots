from __future__ import annotations

from tourism_bots.models import AnalysisResult, BotProfile, SampleOption


def _segments(interests: list[str], primary: str) -> dict[str, int]:
    result: dict[str, int] = {}
    for index, interest in enumerate(interests):
        result[interest] = max(24, 66 - index * 14)
    result[primary] = 86
    return result


def _analysis(
    *,
    headline: str,
    category: str,
    interest: str,
    summary: str,
    advice: str,
    fact: str,
    interests: list[str],
    confidence: int = 86,
) -> AnalysisResult:
    return AnalysisResult(
        headline=headline,
        category=category,
        interest=interest,
        summary=summary,
        advice=advice,
        fact=fact,
        confidence=confidence,
        segments=_segments(interests, interest),
        source="sample",
    )


WINE_INTERESTS = ["новичок", "ценитель", "гастро-фан"]
ECO_INTERESTS = ["активный участник", "наблюдатель", "foodie"]
ACTIVE_INTERESTS = ["экстремальный", "легкий", "семейный"]
CULTURE_INTERESTS = ["дети", "взрослые", "самостоятельные экскурсии"]


PROFILES: dict[str, BotProfile] = {
    "wine": BotProfile(
        slug="wine",
        display_name="WineBot",
        greeting=(
            "Отправьте фото вина или выберите один из примеров. "
            "Я определю категорию напитка, вероятный интерес к винному туризму "
            "и подскажу, какой формат винодельни может подойти."
        ),
        samples_intro="Примеры для быстрого сценария:",
        categories=["красное", "белое", "розовое", "игристое"],
        interests=WINE_INTERESTS,
        platform_button_text="Посмотреть экскурсии на платформе",
        default_platform_url="https://example.com/wine-tours",
        samples=[
            SampleOption(
                code="cabernet",
                emoji="🍷",
                title="Красное выдержанное",
                hint="Плотное красное в бокале",
                result=_analysis(
                    headline="Красное вино для спокойной дегустации",
                    category="красное",
                    interest="ценитель",
                    summary="Такой стиль чаще цепляет людей, которым важны терруар, выдержка и экскурсия по погребам.",
                    advice="Ищите винодельни с вертикальными дегустациями и рассказом о бочковой выдержке.",
                    fact="Красные сорта часто продают лучше после истории о почве, сборе и выдержке.",
                    interests=WINE_INTERESTS,
                ),
            ),
            SampleOption(
                code="sauvignon",
                emoji="🥂",
                title="Белое свежее",
                hint="Легкое белое вино",
                result=_analysis(
                    headline="Белое вино для первого винного маршрута",
                    category="белое",
                    interest="новичок",
                    summary="Легкие белые вина часто приводят пользователей в короткие и понятные экскурсии с базовой дегустацией.",
                    advice="Лучше предлагать маршрут на 1 день с обзором сортов и гастропарой.",
                    fact="Для новичков конверсия выше, когда тур объясняет сорта простым языком без профессионального сленга.",
                    interests=WINE_INTERESTS,
                ),
            ),
            SampleOption(
                code="sparkling",
                emoji="✨",
                title="Игристое и гастро-пара",
                hint="Праздничный формат подачи",
                result=_analysis(
                    headline="Игристое с акцентом на гастрономию",
                    category="игристое",
                    interest="гастро-фан",
                    summary="Игристые вина часто лучше работают в связке с поздним завтраком, сетом или фестивальным форматом.",
                    advice="Покажите маршрут с дегустацией и локальной кухней, а не только посещение производства.",
                    fact="Игристое сильнее вовлекает в тур, когда рядом есть понятный сценарий еды и красивой подачи.",
                    interests=WINE_INTERESTS,
                ),
            ),
        ],
    ),
    "eco": BotProfile(
        slug="eco",
        display_name="EcoBot",
        greeting=(
            "Отправьте фото растения, фермы или агро-продукта. "
            "Я определю категорию эко-интереса и подскажу подходящий фермерский формат."
        ),
        samples_intro="Примеры эко-сценариев:",
        categories=["ферма", "сад", "органическая продукция"],
        interests=ECO_INTERESTS,
        platform_button_text="Посмотреть эко-тур на платформе",
        default_platform_url="https://example.com/eco-tours",
        samples=[
            SampleOption(
                code="orchard",
                emoji="🍎",
                title="Фруктовый сад",
                hint="Сбор яблок и прогулка по саду",
                result=_analysis(
                    headline="Садовый формат с мягким вовлечением",
                    category="сад",
                    interest="наблюдатель",
                    summary="Сады чаще привлекают тех, кому важны сезонность, спокойная прогулка и визуальный опыт.",
                    advice="Лучше показывать формат прогулки, дегустации и короткого мастер-класса.",
                    fact="Садовые туры проще продаются как семейная поездка выходного дня.",
                    interests=ECO_INTERESTS,
                ),
            ),
            SampleOption(
                code="farm",
                emoji="🐐",
                title="Контактная ферма",
                hint="Животные и участие в процессах",
                result=_analysis(
                    headline="Ферма с высоким уровнем вовлечения",
                    category="ферма",
                    interest="активный участник",
                    summary="Контактные фермы сильнее цепляют пользователей, которые хотят не просто смотреть, а участвовать в процессе.",
                    advice="Предлагайте тур с кормлением животных, сыроварением или сбором продукции.",
                    fact="Практические активности лучше удерживают интерес, чем просто экскурсия по территории.",
                    interests=ECO_INTERESTS,
                ),
            ),
            SampleOption(
                code="organic",
                emoji="🥕",
                title="Органическая продукция",
                hint="Локальные овощи и маркет",
                result=_analysis(
                    headline="Органический формат для гастро-аудитории",
                    category="органическая продукция",
                    interest="foodie",
                    summary="Когда акцент на качестве продукта и происхождении ингредиентов, обычно растет интерес со стороны foodie-сегмента.",
                    advice="Лучше вести в тур с дегустацией, локальным рынком и рассказом о происхождении продуктов.",
                    fact="Для foodie-сегмента история происхождения продукта работает почти так же сильно, как вкус.",
                    interests=ECO_INTERESTS,
                ),
            ),
        ],
    ),
    "active": BotProfile(
        slug="active",
        display_name="ActiveBot",
        greeting=(
            "Отправьте фото природной локации или выберите пример. "
            "Я определю тип активности и подберу формат маршрута."
        ),
        samples_intro="Примеры активного туризма:",
        categories=["пеший тур", "водный спорт", "велосипед"],
        interests=ACTIVE_INTERESTS,
        platform_button_text="Посмотреть активные туры на платформе",
        default_platform_url="https://example.com/active-tours",
        samples=[
            SampleOption(
                code="mountain",
                emoji="⛰️",
                title="Горный маршрут",
                hint="Тропа с перепадом высот",
                result=_analysis(
                    headline="Горный маршрут с потенциалом на adventure",
                    category="пеший тур",
                    interest="экстремальный",
                    summary="Горные сцены чаще сигнализируют про интерес к насыщенному маршруту и физической нагрузке.",
                    advice="Покажите перепад высот, длительность и уровень подготовки до бронирования.",
                    fact="Для активной аудитории прозрачность по нагрузке важнее красивого описания локации.",
                    interests=ACTIVE_INTERESTS,
                ),
            ),
            SampleOption(
                code="kayak",
                emoji="🚣",
                title="Озеро и каяки",
                hint="Вода и умеренная активность",
                result=_analysis(
                    headline="Водный маршрут для легкого приключения",
                    category="водный спорт",
                    interest="легкий",
                    summary="Спокойная вода и каяки чаще подходят тем, кто хочет активность без экстремальной нагрузки.",
                    advice="Лучше продавать маршрут как расслабленный outdoor-формат на полдня.",
                    fact="Мягкий водный спорт хорошо конвертируется, если рядом есть видовые точки и фото-остановки.",
                    interests=ACTIVE_INTERESTS,
                ),
            ),
            SampleOption(
                code="cycling",
                emoji="🚴",
                title="Семейный веломаршрут",
                hint="Парк и простая трасса",
                result=_analysis(
                    headline="Велопрогулка для семейного отдыха",
                    category="велосипед",
                    interest="семейный",
                    summary="Пологие дорожки и парковые маршруты обычно лучше подходят для поездки с детьми и без специальной подготовки.",
                    advice="Давайте короткий круговой маршрут, аренду инвентаря и точки отдыха.",
                    fact="Семейные туры лучше работают, когда логистика проста и есть понятные остановки каждые 20-30 минут.",
                    interests=ACTIVE_INTERESTS,
                ),
            ),
        ],
    ),
    "culture": BotProfile(
        slug="culture",
        display_name="CultureBot",
        greeting=(
            "Выберите объект или отправьте фото музея, памятника или фестивальной площадки. "
            "Я определю культурный формат и аудиторию экскурсии."
        ),
        samples_intro="Примеры культурных объектов:",
        categories=["музей", "этностанция", "фестиваль"],
        interests=CULTURE_INTERESTS,
        platform_button_text="Посмотреть культурные туры на платформе",
        default_platform_url="https://example.com/culture-tours",
        samples=[
            SampleOption(
                code="museum",
                emoji="🏛️",
                title="Музейная экспозиция",
                hint="Классический музейный формат",
                result=_analysis(
                    headline="Музей для спокойного познавательного визита",
                    category="музей",
                    interest="взрослые",
                    summary="Классическая экспозиция чаще подходит аудитории, которая хочет вдумчивый формат с историческим контекстом.",
                    advice="Предлагайте экскурсию с куратором или аудиогидом и четким таймингом.",
                    fact="Музейные туры становятся привлекательнее, когда у них есть одна сильная история, а не просто перечень залов.",
                    interests=CULTURE_INTERESTS,
                ),
            ),
            SampleOption(
                code="ethno",
                emoji="🪆",
                title="Этнодеревня",
                hint="Традиционный быт и ремесла",
                result=_analysis(
                    headline="Этностанция с прикладным опытом",
                    category="этностанция",
                    interest="дети",
                    summary="Этноформат с ремеслами и бытовыми сценами хорошо работает на семейную аудиторию и школьные группы.",
                    advice="Покажите мастер-классы, костюмированные элементы и короткие интерактивы.",
                    fact="Для семейного спроса ремесло и участие обычно важнее глубины исторической лекции.",
                    interests=CULTURE_INTERESTS,
                ),
            ),
            SampleOption(
                code="festival",
                emoji="🎭",
                title="Фестиваль",
                hint="Событийный культурный формат",
                result=_analysis(
                    headline="Фестиваль для самостоятельного исследования",
                    category="фестиваль",
                    interest="самостоятельные экскурсии",
                    summary="Фестивальные события чаще выбирают те, кто предпочитает гибкий маршрут и сам собирает впечатления.",
                    advice="Давайте карту площадок, временные слоты и короткие тематические маршруты.",
                    fact="Событийные туры лучше удерживают внимание, когда пользователь видит понятный сценарий перемещения между точками.",
                    interests=CULTURE_INTERESTS,
                ),
            ),
        ],
    ),
}
