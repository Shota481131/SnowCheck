# Streamlitは、PythonだけでWebアプリの画面を作れるライブラリです。
import streamlit as st

# requestsは、OpenWeather APIへHTTPリクエストを送るために使います。
import requests

# base64とPathは、ローカル画像をHTML/CSSに埋め込める形式へ変換するために使います。
import base64
from pathlib import Path

# OpenWeather APIキーは、コードに直接書かずStreamlitのSecretsから読み込みます。
# ローカルでは .streamlit/secrets.toml、デプロイ後はStreamlit Community CloudのSecretsに設定します。
API_KEY = st.secrets.get("OPENWEATHER_API_KEY", "")

# ブラウザタブに表示されるタイトルと、画面幅の使い方を設定します。
st.set_page_config(page_title="スノーチェック", page_icon=None, layout="wide")


def get_image_data_uri(path):
    """assets内の画像を、CSSで直接使えるdata URI形式に変換します。"""
    image_path = Path(path)
    if not image_path.exists():
        return ""
    encoded = base64.b64encode(image_path.read_bytes()).decode("utf-8")
    return f"data:image/png;base64,{encoded}"


# 画面で使う雪山画像を読み込みます。
# GitHubへpushするときは、このassetsフォルダも一緒にpushしてください。
HERO_IMAGE = get_image_data_uri("assets/snowcheck-hero.png")
GIFU_IMAGE = get_image_data_uri("assets/snowcheck-gifu.png")
FUKUI_IMAGE = get_image_data_uri("assets/snowcheck-fukui.png")
SHIGA_IMAGE = get_image_data_uri("assets/snowcheck-shiga.png")
HYOGO_IMAGE = get_image_data_uri("assets/snowcheck-hyogo.png")

# Streamlit標準の見た目をCSSで上書きして、SnowCheckらしい雪山デザインにします。
# unsafe_allow_html=True を使うことで、HTML/CSSをStreamlit画面に埋め込んでいます。
st.markdown(
    """
    <style>
        :root {
            --snow-bg: #f4f8fd;
            --snow-panel: rgba(255, 255, 255, 0.92);
            --snow-line: #dce8f5;
            --snow-blue: #1e6ee9;
            --snow-blue-dark: #0b2c5d;
            --snow-text: #0b2447;
            --snow-muted: #62738d;
            --snow-shadow: 0 16px 38px rgba(24, 73, 128, 0.12);
        }

        [data-testid="stAppViewContainer"] {
            background:
                radial-gradient(circle at 10% 12%, rgba(33, 119, 230, 0.10) 0 120px, transparent 260px),
                radial-gradient(circle at 85% 16%, rgba(149, 211, 255, 0.24) 0 95px, transparent 250px),
                linear-gradient(180deg, #f8fbff 0%, #eef5fc 48%, #f9fbfe 100%);
        }

        [data-testid="stHeader"] {
            background: rgba(255, 255, 255, 0.78);
            backdrop-filter: blur(14px);
            border-bottom: 1px solid var(--snow-line);
        }

        #MainMenu,
        [data-testid="stSidebar"],
        [data-testid="stSidebarCollapsedControl"] {
            display: none;
        }

        .block-container {
            max-width: 1440px;
            padding-top: 1.4rem;
            padding-bottom: 3rem;
        }

        h1, h2, h3, h4, p {
            letter-spacing: 0;
        }

        h1 {
            color: var(--snow-text);
        }

        .snow-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 10px 2px 18px;
        }

        .brand {
            display: flex;
            align-items: center;
            gap: 16px;
            color: var(--snow-text);
            font-size: 34px;
            font-weight: 900;
            line-height: 1;
        }

        .brand-mark {
            width: 62px;
            height: 52px;
            display: grid;
            place-items: center;
            color: var(--snow-blue);
            overflow: visible;
        }

        .brand-mark svg,
        .inline-icon svg,
        .inline-icon svg {
            display: block;
            width: 1em;
            height: 1em;
            stroke: currentColor;
            stroke-width: 2.2;
            stroke-linecap: round;
            stroke-linejoin: round;
            fill: none;
        }

        .brand-mark svg {
            width: 54px;
            height: 46px;
            stroke-width: 2.6;
            overflow: visible;
        }

        .brand-mark .inline-icon {
            width: 54px;
            height: 46px;
            color: var(--snow-blue);
            overflow: visible;
            vertical-align: 0;
        }

        .inline-icon {
            display: inline-grid;
            place-items: center;
            width: 48px;
            height: 48px;
            color: var(--snow-blue);
            vertical-align: middle;
        }

        .filter-row {
            display: flex;
            flex-wrap: wrap;
            gap: 14px;
            margin: 22px 0 22px;
        }

        .chip {
            display: inline-flex;
            align-items: center;
            gap: 9px;
            padding: 12px 18px;
            border-radius: 999px;
            background: var(--snow-panel);
            color: var(--snow-text);
            border: 1px solid var(--snow-line);
            box-shadow: 0 8px 22px rgba(28, 73, 120, 0.08);
            font-weight: 850;
        }

        .chip.active {
            background: linear-gradient(135deg, #3f86f5, #1e6ee9);
            color: #ffffff;
            border-color: transparent;
        }

        .prefecture-heading {
            color: var(--snow-text);
            font-size: 19px;
            font-weight: 950;
            margin: 16px 0 14px;
        }

        .resort-card {
            overflow: hidden;
            margin-bottom: 18px;
            border-radius: 14px;
            background: var(--snow-panel);
            border: 1px solid var(--snow-line);
            box-shadow: var(--snow-shadow);
        }

        .resort-cover {
            height: 112px;
            background-size: cover;
            background-position: center 42%;
            position: relative;
        }

        .resort-cover.gifu {
            background-image: linear-gradient(90deg, rgba(17, 80, 170, 0.42), rgba(255, 255, 255, 0.0)), url("{GIFU_IMAGE}");
            background-position: center 42%;
        }

        .resort-cover.fukui {
            background-image: linear-gradient(90deg, rgba(10, 83, 132, 0.48), rgba(255, 255, 255, 0.0)), url("{FUKUI_IMAGE}");
            background-position: 58% 34%;
        }

        .resort-cover.shiga {
            background-image: linear-gradient(90deg, rgba(39, 118, 153, 0.44), rgba(255, 255, 255, 0.0)), url("{SHIGA_IMAGE}");
            background-position: 42% 50%;
        }

        .resort-cover.hyogo {
            background-image: linear-gradient(90deg, rgba(35, 91, 168, 0.42), rgba(255, 255, 255, 0.0)), url("{HYOGO_IMAGE}");
            background-position: 68% 46%;
        }

        .resort-body {
            padding: 20px 24px 14px;
        }

        .resort-top {
            display: grid;
            grid-template-columns: 1fr auto;
            gap: 18px;
            align-items: start;
            margin-bottom: 18px;
        }

        .resort-name {
            color: var(--snow-text);
            font-size: 21px;
            font-weight: 950;
            line-height: 1.25;
            margin-bottom: 4px;
        }

        .official-link {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            min-height: 38px;
            padding: 0 14px;
            border-radius: 999px;
            border: 1px solid var(--snow-line);
            background: rgba(255, 255, 255, 0.68);
            color: var(--snow-blue);
            font-size: 13px;
            font-weight: 900;
            text-decoration: none;
            white-space: nowrap;
        }

        .official-link-placeholder {
            display: block;
            width: 1px;
            height: 1px;
        }

        .stat-grid {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            border-top: 1px solid var(--snow-line);
            border-bottom: 1px solid var(--snow-line);
        }

        .stat-cell {
            min-height: 132px;
            padding: 18px 14px 16px;
            border-right: 1px solid var(--snow-line);
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: flex-start;
            gap: 12px;
            text-align: center;
        }

        .stat-cell:last-child {
            border-right: none;
        }

        .stat-cell small {
            display: block;
            min-height: 18px;
            color: var(--snow-muted);
            font-size: 14px;
            font-weight: 850;
            margin-bottom: 0;
        }

        .stat-cell b {
            min-height: 68px;
            display: flex;
            align-items: center;
            justify-content: center;
            color: var(--snow-text);
            font-size: 24px;
            font-weight: 950;
            line-height: 1.2;
            max-width: 100%;
            overflow-wrap: anywhere;
        }

        .stat-cell b.risk-list {
            min-height: 68px;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            gap: 4px;
            color: var(--snow-text);
            font-weight: 950;
            line-height: 1.15;
            text-align: center;
        }

        .stat-cell b.risk-list.count-1 {
            font-size: 24px !important;
        }

        .stat-cell b.risk-list.count-2 {
            font-size: 19px !important;
        }

        .stat-cell b.risk-list.count-3 {
            font-size: 17px !important;
        }

        .stat-cell b.risk-list.count-4,
        .stat-cell b.risk-list.count-5 {
            font-size: 15px !important;
            gap: 3px !important;
        }

        .weather-value {
            min-height: 68px;
            display: flex;
            align-items: center;
            justify-content: center;
            color: var(--snow-text);
            font-size: 58px;
            line-height: 1;
            max-width: 100%;
        }

        .weather-value .inline-icon {
            width: 72px;
            height: 72px;
            color: var(--snow-blue);
            flex: 0 0 auto;
        }

        .stat-cell span {
            color: var(--snow-text);
            font-size: 12px;
            font-weight: 800;
        }

        .status-grid {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 14px;
            padding-top: 13px;
        }

        .status-item {
            color: var(--snow-text);
            font-weight: 900;
            font-size: 14px;
        }

        .status-item small {
            display: block;
            color: var(--snow-muted);
            font-size: 12px;
            margin-bottom: 4px;
        }

        .legend {
            color: var(--snow-text);
            font-weight: 850;
            line-height: 2;
        }

        .dot {
            display: inline-block;
            width: 12px;
            height: 12px;
            margin-right: 8px;
            border-radius: 50%;
            background: #2faf4b;
        }

        [data-testid="stMetric"] {
            background: var(--snow-panel);
            border: 1px solid var(--snow-line);
            border-radius: 12px;
            padding: 10px 12px;
            box-shadow: 0 8px 20px rgba(24, 73, 128, 0.08);
        }

        .filter-panel {
            padding: 18px 20px;
            margin: 22px 0 22px;
            border-radius: 14px;
            background: var(--snow-panel);
            border: 1px solid var(--snow-line);
            box-shadow: var(--snow-shadow);
        }

        .filter-popovers {
            display: flex;
            gap: 14px;
            flex-wrap: wrap;
            margin: 22px 0;
        }

        div[data-testid="stPopover"] > button {
            min-height: 48px;
            border-radius: 999px;
            padding: 0 18px;
            border: 1px solid var(--snow-line);
            background: var(--snow-panel);
            color: var(--snow-text);
            box-shadow: 0 8px 22px rgba(28, 73, 120, 0.08);
            font-weight: 850;
        }

        div[data-testid="stPopover"] > button:hover,
        div[data-testid="stPopover"] > button:focus {
            border-color: var(--snow-blue);
            color: var(--snow-blue);
        }

        div[data-testid="stPills"] button[aria-pressed="true"],
        div[data-testid="stPills"] button[aria-selected="true"],
        div[data-testid="stPills"] button[aria-checked="true"],
        div[data-testid="stPills"] button[kind="primary"],
        div[data-testid="stPills"] button[data-selected="true"],
        div[data-testid="stPills"] [role="radio"][aria-checked="true"],
        div[data-testid="stPills"] [role="checkbox"][aria-checked="true"],
        div[data-testid="stPills"] label:has(input:checked),
        div[data-testid="stPills"] div:has(> input:checked),
        div[data-testid="stPills"] input:checked + div,
        div[data-testid="stPills"] input:checked + span {
            background: rgba(30, 110, 233, 0.10) !important;
            background-color: rgba(30, 110, 233, 0.10) !important;
            border-color: var(--snow-blue) !important;
            color: var(--snow-blue) !important;
            box-shadow: inset 0 0 0 1px var(--snow-blue) !important;
        }

        div[data-testid="stPills"] button[aria-pressed="true"] *,
        div[data-testid="stPills"] button[aria-selected="true"] *,
        div[data-testid="stPills"] button[aria-checked="true"] *,
        div[data-testid="stPills"] button[kind="primary"] *,
        div[data-testid="stPills"] button[data-selected="true"] *,
        div[data-testid="stPills"] [role="radio"][aria-checked="true"] *,
        div[data-testid="stPills"] [role="checkbox"][aria-checked="true"] *,
        div[data-testid="stPills"] label:has(input:checked) *,
        div[data-testid="stPills"] div:has(> input:checked) *,
        div[data-testid="stPills"] input:checked + div *,
        div[data-testid="stPills"] input:checked + span * {
            color: var(--snow-blue) !important;
        }

        div[data-testid="stPills"] button {
            --primary-color: var(--snow-blue) !important;
            --primary: var(--snow-blue) !important;
        }

        div[data-testid="stPills"] button:hover {
            border-color: var(--snow-blue) !important;
            color: var(--snow-blue) !important;
        }

        [data-testid="stTabs"] [role="tab"] {
            position: relative;
            display: inline-flex;
            align-items: center;
            gap: 10px;
            padding: 16px 18px 18px;
            color: var(--snow-text);
            font-weight: 900;
            border-bottom: none;
        }

        [data-testid="stTabs"] [role="tablist"] {
            justify-content: flex-start;
            gap: 28px;
            border-bottom: 1px solid var(--snow-line);
        }

        [data-testid="stTabs"] [role="tab"][aria-selected="true"] {
            color: var(--snow-blue);
        }

        [data-testid="stTabs"] [role="tab"][aria-selected="true"]::after {
            content: "";
            position: absolute;
            left: 10px;
            right: 10px;
            bottom: 0;
            height: 4px;
            border-radius: 999px;
            background: var(--snow-blue);
        }

        [data-testid="stTabs"] [data-baseweb="tab-highlight"],
        [data-testid="stTabs"] [data-baseweb="tab-border"] {
            display: none;
        }

        [data-testid="stTabs"] [role="tab"]::before {
            display: inline-block;
            color: currentColor;
            font-size: 22px;
            line-height: 1;
        }

        [data-testid="stTabs"] [role="tab"]:nth-child(1)::before {
            content: "▲";
        }

        [data-testid="stTabs"] [role="tab"]:nth-child(2)::before {
            content: "☰";
        }

        [data-testid="stTabs"] [role="tab"]:nth-child(3)::before {
            content: "△";
        }

        @media (prefers-color-scheme: dark) {
            :root {
                --snow-bg: #081827;
                --snow-panel: rgba(12, 28, 45, 0.92);
                --snow-line: rgba(156, 199, 238, 0.24);
                --snow-blue: #65a7ff;
                --snow-blue-dark: #dcecff;
                --snow-text: #e8f4ff;
                --snow-muted: #aebfd3;
                --snow-shadow: 0 18px 42px rgba(0, 0, 0, 0.30);
            }

            [data-testid="stAppViewContainer"] {
                background:
                    radial-gradient(circle at 10% 12%, rgba(72, 146, 246, 0.18) 0 130px, transparent 260px),
                    radial-gradient(circle at 88% 16%, rgba(148, 213, 255, 0.16) 0 100px, transparent 250px),
                    linear-gradient(180deg, #071521 0%, #102940 56%, #071521 100%);
            }

            [data-testid="stHeader"] {
                background: rgba(6, 19, 31, 0.82);
            }

            .stat-cell small,
            .status-item small {
                color: var(--snow-muted);
            }
        }

        @media (max-width: 920px) {
            .snow-header {
                justify-content: flex-start;
            }

            .brand {
                font-size: 30px;
            }

            div[data-testid="stHorizontalBlock"] {
                flex-wrap: wrap;
            }

            div[data-testid="stHorizontalBlock"] > div[data-testid="column"] {
                flex: 1 1 100% !important;
                width: 100% !important;
                min-width: 100% !important;
            }

            .stat-grid,
            .status-grid {
                grid-template-columns: 1fr;
            }

            .stat-cell {
                border-right: none;
                border-bottom: 1px solid var(--snow-line);
            }

            .stat-cell:last-child {
                border-bottom: none;
            }
        }
    </style>
    """.replace("{HERO_IMAGE}", HERO_IMAGE)
    .replace("{GIFU_IMAGE}", GIFU_IMAGE)
    .replace("{FUKUI_IMAGE}", FUKUI_IMAGE)
    .replace("{SHIGA_IMAGE}", SHIGA_IMAGE)
    .replace("{HYOGO_IMAGE}", HYOGO_IMAGE),
    unsafe_allow_html=True,
)

@st.cache_data(ttl=600, show_spinner=False)
def get_weather_data(lat, lon):
    """OpenWeather APIから、指定した緯度・経度の現在天気を取得します。"""
    # APIキーが未設定の場合は、APIを呼ばずにNoneを返します。
    # これにより、デプロイ直後にSecretsを設定し忘れてもアプリ自体は落ちにくくなります。
    if not API_KEY:
        return None

    # units=metricで摂氏、lang=jaで日本語の天気説明を取得します。
    url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={API_KEY}&units=metric&lang=ja"
    try:
        # timeoutを設定して、API応答が遅いときにアプリが固まり続けるのを防ぎます。
        response = requests.get(url, timeout=8)
    except requests.RequestException:
        return None

    if response.status_code == 200:
        return response.json()
    return None


def get_weather_icon(weather):
    """APIから返ってきた天気説明に合わせて、カードに表示する天気アイコンを決めます。"""
    if "雪" in weather:
        return "❄️"
    if "雨" in weather:
        return "☔"
    if "曇" in weather:
        return "☁️"
    if "晴" in weather:
        return "☀️"
    return "🌤️"


def icon_svg(name):
    """ロゴなどに使う小さなSVGアイコンをHTML文字列として返します。"""
    icons = {
        "logo": """
            <svg viewBox="-3 -3 30 30" aria-hidden="true">
                <path d="M3 19h18" />
                <path d="M4 17 9.5 7l3.1 5.4L15 9l5 8" />
                <path d="M8.2 14.2h7.6" />
            </svg>
        """,
        "snow": """
            <svg viewBox="0 0 24 24" aria-hidden="true">
                <path d="M12 3v18" />
                <path d="m7 5 5 4 5-4" />
                <path d="m7 19 5-4 5 4" />
                <path d="M4 8.5 20 15.5" />
                <path d="m5.5 14.5 6.5.5-3.5 5" />
                <path d="M20 8.5 4 15.5" />
                <path d="m18.5 14.5-6.5.5 3.5 5" />
            </svg>
        """,
        "rain": """
            <svg viewBox="0 0 24 24" aria-hidden="true">
                <path d="M7 17a5 5 0 1 1 1.1-9.9A6.5 6.5 0 0 1 20 10.8 4.2 4.2 0 0 1 18 19" />
                <path d="M8 20v1" />
                <path d="M12 19v2" />
                <path d="M16 20v1" />
            </svg>
        """,
        "cloud": """
            <svg viewBox="0 0 24 24" aria-hidden="true">
                <path d="M7 18a5 5 0 1 1 1.1-9.9A6.5 6.5 0 0 1 20 11a4 4 0 0 1-2 7H7Z" />
            </svg>
        """,
        "sun": """
            <svg viewBox="0 0 24 24" aria-hidden="true">
                <circle cx="12" cy="12" r="4.2" />
                <path d="M12 2.5v2" />
                <path d="M12 19.5v2" />
                <path d="M4.6 4.6 6 6" />
                <path d="m18 18 1.4 1.4" />
                <path d="M2.5 12h2" />
                <path d="M19.5 12h2" />
                <path d="M4.6 19.4 6 18" />
                <path d="m18 6 1.4-1.4" />
            </svg>
        """,
        "wind": """
            <svg viewBox="0 0 24 24" aria-hidden="true">
                <path d="M3 8h12a3 3 0 1 0-3-3" />
                <path d="M3 12h17" />
                <path d="M3 16h10a3 3 0 1 1-3 3" />
            </svg>
        """,
        "temp": """
            <svg viewBox="0 0 24 24" aria-hidden="true">
                <path d="M14 14.8V5a4 4 0 0 0-8 0v9.8a6 6 0 1 0 8 0Z" />
                <path d="M10 6v8" />
            </svg>
        """,
        "risk": """
            <svg viewBox="0 0 24 24" aria-hidden="true">
                <path d="M12 3 22 20H2L12 3Z" />
                <path d="M12 9v4" />
                <path d="M12 17h.01" />
            </svg>
        """,
    }
    return f'<span class="inline-icon">{icons.get(name, icons["cloud"])}</span>'


def get_resort_snapshot(resort):
    """1つのスキー場について、山頂とふもとの天気データをまとめます。"""
    # 山頂とふもとを分けて取得することで、山頂気温と路面凍結リスクを別々に判断できます。
    data_top = get_weather_data(resort["top"][0], resort["top"][1])
    data_base = get_weather_data(resort["base"][0], resort["base"][1])
    if not data_top or not data_base:
        return None

    # APIレスポンスから、画面表示やリスク判定に必要な値だけを取り出します。
    weather = data_top["weather"][0]["description"]
    top_temp = round(data_top["main"]["temp"])
    base_temp = round(data_base["main"]["temp"])
    wind = round(data_top["wind"]["speed"], 1)

    return {
        "weather": weather,
        "top_temp": top_temp,
        "base_temp": base_temp,
        "wind": wind,
        "icon": get_weather_icon(weather),
    }


def render_header():
    """画面上部のSnowCheckロゴを表示します。"""
    st.markdown(
        f"""
        <div class="snow-header">
            <div class="brand"><div class="brand-mark">{icon_svg("logo")}</div><span>SnowCheck</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_filter_controls():
    """地域・天気・コンディションの絞り込みUIを表示し、選択結果を返します。"""
    area_col, weather_col, condition_col = st.columns([0.9, 0.9, 1.2], gap="small")

    with area_col:
        with st.popover("地域", icon=":material/location_on:"):
            selected_areas = st.pills(
                "選択エリア",
                options=list(RESORTS.keys()),
                default=list(RESORTS.keys()),
                selection_mode="multi",
            )

    with weather_col:
        with st.popover("天気", icon=":material/ac_unit:"):
            selected_weather = st.pills(
                "天気",
                options=["すべて", "雪", "雨", "晴", "曇"],
                default="すべて",
            )

    with condition_col:
        with st.popover("コンディション", icon=":material/report:"):
            selected_condition = st.pills(
                "コンディション",
                options=["すべて", "路面凍結リスク大", "凍結注意", "強風", "パウダー", "アイスバーン", "良好"],
                default="すべて",
            )

    return selected_areas or [], selected_weather or "すべて", selected_condition or "すべて"


def get_alerts(top_temp, base_temp, wind, weather):
    """気温・風速・天気から、表示すべきリスクやコンディションを判定します。"""
    alerts = []

    # ふもとの気温が低い場合は、道路の凍結リスクを優先して判定します。
    if base_temp <= 3 and ("雪" in weather or "雨" in weather):
        alerts.append({"label": "路面凍結リスク大", "class": "danger"})
    elif base_temp <= 3:
        alerts.append({"label": "凍結注意", "class": "warning"})

    # 山頂の風が強い場合は、リフト運休や視界不良につながる可能性があります。
    if wind >= 10:
        alerts.append({"label": "強風", "class": "danger"})

    # 雪質の目安として、パウダーやアイスバーンも判定します。
    if top_temp <= -2 and "雪" in weather:
        alerts.append({"label": "パウダー", "class": "success"})
    elif top_temp <= 0 and ("晴" in weather or "曇" in weather):
        alerts.append({"label": "アイスバーン", "class": "info"})

    if not alerts:
        alerts.append({"label": "良好", "class": "success"})

    return alerts


def get_primary_risk(snapshot):
    """複数のリスクを短く1行で表したい場合に使う補助関数です。"""
    alerts = get_alerts(snapshot["top_temp"], snapshot["base_temp"], snapshot["wind"], snapshot["weather"])
    labels = [alert["label"] for alert in alerts]

    if labels == ["良好"]:
        return "良好"

    if len(labels) <= 2:
        return "+".join(labels)

    return f"{'+'.join(labels[:2])}+{len(labels) - 2}"


def render_risk_value(snapshot):
    """カード内のリスク表示用に、HTMLテキストと文字サイズを返します。"""
    alerts = get_alerts(snapshot["top_temp"], snapshot["base_temp"], snapshot["wind"], snapshot["weather"])
    labels = [alert["label"] for alert in alerts]

    # リスクが複数あるときは縦に並べるため、数に応じて少し文字を小さくします。
    font_sizes = {1: 24, 2: 19, 3: 17, 4: 15, 5: 14}
    font_size = font_sizes.get(min(len(labels), 5), 14)
    risk_text = "<br>".join(labels)
    return risk_text, font_size


def get_condition_labels(snapshot):
    """絞り込み処理で使うため、リスク名だけのリストを作ります。"""
    if not snapshot:
        return []
    return [alert["label"] for alert in get_alerts(snapshot["top_temp"], snapshot["base_temp"], snapshot["wind"], snapshot["weather"])]


def matches_filters(row, selected_weather, selected_condition):
    """スキー場カードが現在の絞り込み条件に合っているか確認します。"""
    _, _, snapshot = row
    if not snapshot:
        return False

    if selected_weather != "すべて" and selected_weather not in snapshot["weather"]:
        return False

    if selected_condition != "すべて" and selected_condition not in get_condition_labels(snapshot):
        return False

    return True


def get_prefecture_class(prefecture):
    """県名に対応するCSSクラス名を返し、県ごとの雪山画像を切り替えます。"""
    classes = {
        "岐阜県": "gifu",
        "福井県": "fukui",
        "滋賀県": "shiga",
        "兵庫県": "hyogo",
    }
    return classes.get(prefecture, "gifu")


def render_resort_card(prefecture, resort, snapshot):
    """1つのスキー場カードをHTMLで表示します。"""
    if not snapshot:
        st.info(f"{resort['name']}のデータ取得待機中...")
        return

    # リスク表示は、複数件になった場合でもカード内に収まるように文字サイズを調整します。
    risk_text, risk_font_size = render_risk_value(snapshot)
    prefecture_class = get_prefecture_class(prefecture)

    # 公式サイトURLが登録されている場合だけ、右側にリンクボタンを表示します。
    official_link = '<span class="official-link-placeholder"></span>'
    if resort.get("url"):
        official_link = f'<a class="official-link" href="{resort["url"]}" target="_blank">公式サイト ↗</a>'

    st.markdown(
        f"""
        <div class="resort-card">
            <div class="resort-cover {prefecture_class}"></div>
            <div class="resort-body">
                <div class="resort-top">
                    <div>
                        <div class="resort-name">{resort['name']}</div>
                    </div>
                    {official_link}
                </div>
                <div class="stat-grid">
                    <div class="stat-cell"><small>天気</small><div class="weather-value">{snapshot['icon']}</div></div>
                    <div class="stat-cell"><small>気温</small><b>{snapshot['top_temp']}℃</b></div>
                    <div class="stat-cell"><small>風速</small><b>{snapshot['wind']}m/s</b></div>
                    <div class="stat-cell"><small>リスク</small><b class="risk-list" style="font-size: {risk_font_size}px !important;">{risk_text}</b></div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def display_advanced_alerts(top_temp, base_temp, wind, weather):
    """シミュレーターなどで、判定されたアラートの説明文を表示します。"""
    st.markdown("#### リスク＆コンディション予測")
    
    alert_count = 0
    if base_temp <= 3 and ("雪" in weather or "雨" in weather):
        st.error(f"【路面凍結リスク大】ふもと {base_temp}℃。スタッドレス必須！")
        alert_count += 1
    elif base_temp <= 3:
        st.warning(f"【凍結注意】ふもと {base_temp}℃。日陰の凍結に注意して運転してください。")
        alert_count += 1

    if wind >= 10:
        st.error(f"【強風】風速 {wind}m/s。トップリフトの運休や視界不良の可能性があります。")
        alert_count += 1

    if top_temp <= -2 and "雪" in weather:
        st.success("【パウダー】極上の雪質が期待できます。")
        alert_count += 1
    elif top_temp <= 0 and ("晴" in weather or "曇" in weather):
        st.info("【アイスバーン】降雪がなく冷え込んでいるため、ガチガチの可能性があります。")
        alert_count += 1

    if alert_count == 0:
        st.success("現在、目立ったリスクはありません。安全運転で楽しんできてください！")

# 表示対象のスキー場データです。
# topは山頂付近、baseはふもと付近の緯度・経度を表します。
# urlはカード右側に表示する公式サイトリンクです。
RESORTS = {
    "岐阜県": [
        {"name": "鷲ヶ岳スキー場", "top": (35.98, 136.93), "base": (35.95, 136.91), "url": "https://ski.washigatake.jp/"},
        {"name": "ホワイトピアたかす", "top": (36.01, 136.92), "base": (35.95, 136.91), "url": "https://whitepia.jp/"},
        {"name": "高鷲スノーパーク", "top": (35.99, 136.92), "base": (35.95, 136.91), "url": "https://www.takasu.gr.jp/"},
        {"name": "ダイナランド", "top": (35.98, 136.90), "base": (35.95, 136.91), "url": "https://www.dynaland.co.jp/"},
        {"name": "めいほうスキー場", "top": (35.96, 137.04), "base": (35.74, 136.96), "url": "https://www.meihoski.co.jp/"}
    ],
    "福井県": [
        {"name": "スキージャム勝山", "top": (36.06, 136.56), "base": (36.08, 136.48), "url": "https://www.skijam.jp/winter/"}
    ],
    "滋賀県": [
        {"name": "グランスノー奥伊吹", "top": (35.43, 136.40), "base": (35.36, 136.46), "url": "https://www.okuibuki.co.jp/"}
    ],
    "兵庫県": [
        {"name": "おじろスキー場", "top": (35.43, 134.55), "base": (35.39, 134.78), "url": "https://www.ojiro.or.jp/"},
        {"name": "ハチ北高原スキー場", "top": (35.39, 134.52), "base": (35.39, 134.78), "url": "https://www.hachi-hachikita.co.jp/"}
    ]
}

# ここから実際の画面を組み立てます。
render_header()

# Streamlitのtabsを使い、3つの画面を切り替えられるようにします。
tab1, tab2, tab3 = st.tabs(["ダッシュボード", "シミュレーター", "アラート一覧"])

# ＝＝＝ タブ1: メインのダッシュボード画面 ＝＝＝
with tab1:
    # ユーザーが選んだ絞り込み条件を受け取ります。
    selected_areas, selected_weather, selected_condition = render_filter_controls()

    if not selected_areas:
        st.warning("表示するエリアを1つ以上選択してください。")
    else:
        # 選択されたエリア内の全スキー場について、APIから現在値を取得します。
        resort_rows = []
        for prefecture in selected_areas:
            for resort in RESORTS[prefecture]:
                snapshot = get_resort_snapshot(resort)
                resort_rows.append((prefecture, resort, snapshot))

        # 天気・コンディションの条件に合うカードだけを残します。
        filtered_rows = [row for row in resort_rows if matches_filters(row, selected_weather, selected_condition)]

        if not any(row[2] for row in resort_rows):
            st.error("天気データを取得できませんでした。APIキーや通信状況を確認してください。")
        elif not filtered_rows:
            st.info("条件に一致するスキー場がありません。絞り込み条件を変更してください。")
        else:
            # PCでは2列、スマホではCSSにより1列表示になるようにしています。
            for prefecture in selected_areas:
                st.markdown(f'<div class="prefecture-heading">{prefecture}</div>', unsafe_allow_html=True)
                pref_rows = [row for row in filtered_rows if row[0] == prefecture]
                if not pref_rows:
                    st.caption("このエリアには現在の絞り込み条件に一致するスキー場がありません。")
                    continue

                card_cols = st.columns(2, gap="medium")
                for index, (_, resort, snapshot) in enumerate(pref_rows):
                    with card_cols[index % 2]:
                        render_resort_card(prefecture, resort, snapshot)

# ＝＝＝ タブ2: テスト用シミュレーター画面 ＝＝＝
with tab2:
    st.header("動作確認シミュレーター")
    st.write("スライダーを動かして、リスク表示が正しく変わるかテストします。")
    
    # APIを使わず、手入力した値だけでリスク判定を確認するためのテスト画面です。
    col_test1, col_test2 = st.columns(2)
    with col_test1:
        test_top_temp = st.slider("山頂の気温 (℃)", min_value=-15, max_value=10, value=0)
        test_base_temp = st.slider("ふもとの気温 (℃)", min_value=-10, max_value=15, value=5)
    with col_test2:
        test_wind = st.slider("風速 (m/s)", min_value=0, max_value=25, value=5)
        test_weather = st.selectbox("天候", ["晴", "曇", "雨", "雪", "大雪"])

    st.markdown("### プレビュー")
    simulator_snapshot = {
        "weather": test_weather,
        "top_temp": test_top_temp,
        "base_temp": test_base_temp,
        "wind": test_wind,
        "icon": get_weather_icon(test_weather),
    }

    # ダッシュボードと同じカード部品を使うことで、表示崩れを見つけやすくしています。
    render_resort_card(
        "岐阜県",
        {"name": "シミュレーター", "url": ""},
        simulator_snapshot,
    )

# ＝＝＝ タブ3: アラート条件一覧 ＝＝＝
with tab3:
    st.header("アラート発令条件一覧")
    st.write("以下の条件に基づいて自動的にアラートやコンディション予測を表示します。")
    
    st.subheader("運転リスク")
    st.error("**【路面凍結リスク大】**\n\n条件：ふもとの気温が **3℃以下** かつ 天候が **雪 または 雨**\n\n対応：スタッドレスタイヤ・チェーンが必須の危険な状態です。")
    st.warning("**【凍結注意】**\n\n条件：ふもとの気温が **3℃以下**\n\n対応：日陰や橋の上など、局所的な凍結に注意して運転してください。")
    
    st.subheader("滑走リスク")
    st.error("**【強風】**\n\n条件：山頂の風速が **10m/s以上**\n\n対応：トップリフトの運休や、視界不良（ホワイトアウト）の可能性があります。")
    
    st.subheader("コンディション予測")
    st.success("**【パウダー】**\n\n条件：山頂の気温が **-2℃以下** かつ 天候が **雪**\n\n状態：極上のふかふか雪（パウダースノー）が期待できる最高のコンディションです！")
    st.info("**【アイスバーン】**\n\n条件：山頂の気温が **0℃以下** かつ 天候が **晴 または 曇**\n\n状態：降雪がなく冷え込んでいるため、雪面が硬く凍っている（ガチガチの）可能性があります。")
    st.success("**【良好】**\n\n条件：上記のリスクや注意条件に当てはまらない状態\n\n状態：目立ったリスクはありません。安全運転で楽しんできてください。")
