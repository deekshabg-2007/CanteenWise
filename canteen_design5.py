
import streamlit as st
import pandas as pd
import os
import io
import wave
import math
import struct
import base64
from pathlib import Path
from datetime import date, datetime

# =========================================================
# 1. PAGE SETTINGS
# =========================================================

st.set_page_config(
    page_title="CanteenWise 2.0",
    page_icon="🍱",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent
FILE_NAME = BASE_DIR / "canteen_food_records.csv"
FEEDBACK_FILE = BASE_DIR / "canteen_feedback.csv"

COLUMNS = [
    "Date", "Meal Type", "Food Item",
    "Prepared (kg)", "Served (kg)", "Donated (kg)",
    "Wasted (kg)", "Waste Percentage",
    "Cost Per Kg", "Financial Loss"
]

INPUT_COLUMNS = [
    "Date", "Food Item", "Prepared (kg)",
    "Served (kg)", "Donated (kg)", "Cost Per Kg"
]

NUMERIC_COLUMNS = [
    "Prepared (kg)", "Served (kg)",
    "Donated (kg)", "Cost Per Kg"
]

FEEDBACK_COLUMNS = [
    "Submitted At", "Date", "Time",
    "Respondent Type", "Food Item", "Rating", "Comments"
]

MEALS = ["Breakfast", "Lunch", "Snacks", "Dinner"]

# =========================================================
# 2. WEBSITE DESIGN
# =========================================================

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg,#f1faf3,#e7f5eb,#fbfefb);
    color: #173d2b;
}
[data-testid="stSidebar"] {
    background: #e0f1e5;
}
[data-testid="stSidebar"] * {
    color: #17452d;
}
.hero {
    background: linear-gradient(110deg,#123d2e,#168354);
    padding: 28px;
    border-radius: 20px;
    margin-bottom: 20px;
}
.hero h1 {
    color: white;
    font-size: 36px;
    font-weight: 800;
    margin: 0;
}
.hero p {
    color: #e1f5e8;
    font-size: 15px;
}
div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #d0e6d6;
    padding: 16px;
    border-radius: 14px;
    box-shadow: 0 3px 10px rgba(20,80,45,0.07);
}
div[data-testid="stMetricLabel"] {
    color: #42634d !important;
}
div[data-testid="stMetricValue"] {
    color: #17623b !important;
}
.stButton button,
.stDownloadButton button,
.stFormSubmitButton button {
    background: #167747;
    color: white !important;
    border-radius: 10px;
    font-weight: bold;
    border: none;
    min-height: 42px;
}
.stButton button:hover,
.stDownloadButton button:hover,
.stFormSubmitButton button:hover {
    background: #105d36;
    color: white !important;
}
input, textarea {
    background: white !important;
    color: #173d2b !important;
}
</style>
""", unsafe_allow_html=True)

# =========================================================
# 3. DATA FUNCTIONS
# =========================================================

def empty_data():
    return pd.DataFrame(columns=COLUMNS)


def empty_feedback():
    return pd.DataFrame(columns=FEEDBACK_COLUMNS)


def calculate_values(data):
    data = data.copy()

    for column in NUMERIC_COLUMNS:
        data[column] = pd.to_numeric(
            data[column], errors="coerce"
        )

    data["Wasted (kg)"] = (
        data["Prepared (kg)"]
        - data["Served (kg)"]
        - data["Donated (kg)"]
    )

    data["Waste Percentage"] = (
        data["Wasted (kg)"]
        / data["Prepared (kg)"].replace(0, float("nan"))
    ) * 100

    data["Waste Percentage"] = data["Waste Percentage"].fillna(0)

    data["Financial Loss"] = (
        data["Wasted (kg)"] * data["Cost Per Kg"]
    )

    return data[COLUMNS]


def validate_input_data(data):
    if data.empty:
        return "The file contains no records."

    if data["Date"].isna().any():
        return "Some dates are missing or invalid."

    if data["Food Item"].isna().any():
        return "Some food item names are missing."

    if data["Food Item"].astype(str).str.strip().eq("").any():
        return "Food item names cannot be empty."

    for column in NUMERIC_COLUMNS:
        data[column] = pd.to_numeric(
            data[column], errors="coerce"
        )

    if data[NUMERIC_COLUMNS].isna().any().any():
        return "Some quantity or cost values are invalid."

    if (data[NUMERIC_COLUMNS] < 0).any().any():
        return "Negative quantities and costs are not allowed."

    if (data["Prepared (kg)"] <= 0).any():
        return "Prepared quantity must be greater than zero."

    if (
        data["Served (kg)"] + data["Donated (kg)"]
        > data["Prepared (kg)"]
    ).any():
        return "Served and donated quantity cannot exceed prepared quantity."

    return None


def load_data():
    if FILE_NAME.exists():
        try:
            saved = pd.read_csv(FILE_NAME)

            if saved.empty:
                return empty_data()

            if not all(c in saved.columns for c in INPUT_COLUMNS):
                return empty_data()

            saved["Date"] = pd.to_datetime(
                saved["Date"], errors="coerce"
            ).dt.date

            if "Meal Type" not in saved.columns:
                saved["Meal Type"] = "Not specified"

            saved["Meal Type"] = (
                saved["Meal Type"]
                .fillna("Not specified")
                .astype(str)
                .str.strip()
                .replace("", "Not specified")
            )

            saved["Food Item"] = (
                saved["Food Item"].astype("string").str.strip()
            )

            for column in NUMERIC_COLUMNS:
                saved[column] = pd.to_numeric(
                    saved[column], errors="coerce"
                )

            error = validate_input_data(saved)

            if error:
                st.warning(error)
                return empty_data()

            return calculate_values(saved)

        except Exception as error:
            st.warning(f"Could not load saved records: {error}")

    return empty_data()


def save_data(data):
    data[COLUMNS].to_csv(FILE_NAME, index=False)


def load_feedback():
    if FEEDBACK_FILE.exists():
        try:
            feedback = pd.read_csv(FEEDBACK_FILE)

            for column in FEEDBACK_COLUMNS:
                if column not in feedback.columns:
                    feedback[column] = ""

            feedback = feedback[FEEDBACK_COLUMNS].copy()

            feedback["Rating"] = pd.to_numeric(
                feedback["Rating"], errors="coerce"
            )

            feedback = feedback.dropna(
                subset=["Food Item", "Rating"]
            )

            return feedback

        except Exception as error:
            st.warning(f"Could not load feedback: {error}")

    return empty_feedback()


def save_feedback(feedback):
    feedback[FEEDBACK_COLUMNS].to_csv(
        FEEDBACK_FILE, index=False
    )


# =========================================================
# 4. CORRECTED CSV UPLOAD FUNCTION
# =========================================================

def prepare_uploaded_csv(uploaded_data):

    data = uploaded_data.copy()

    # Clean CSV column headings
    data.columns = data.columns.astype(str).str.strip()

    # Recognize different column heading formats
    aliases = {
        "date": "Date",
        "item name": "Food Item",
        "food item": "Food Item",
        "food": "Food Item",

        "meal": "Meal Type",
        "meal type": "Meal Type",
        "meal category": "Meal Type",

        "prepared in kg": "Prepared (kg)",
        "prepared (kg)": "Prepared (kg)",
        "prepared": "Prepared (kg)",

        "served in kg": "Served (kg)",
        "served (kg)": "Served (kg)",
        "served": "Served (kg)",

        "donated in kg": "Donated (kg)",
        "donated (kg)": "Donated (kg)",
        "donated": "Donated (kg)",

        "preparation cost per kg": "Cost Per Kg",
        "cost per kg": "Cost Per Kg",
        "cost/kg": "Cost Per Kg"
    }

    rename_map = {}

    for column in data.columns:
        cleaned = column.strip().lower()

        if cleaned in aliases:
            rename_map[column] = aliases[cleaned]

    data = data.rename(columns=rename_map)

    # Check required columns
    missing = [
        column for column in INPUT_COLUMNS
        if column not in data.columns
    ]

    if missing:
        raise ValueError(
            "Missing CSV columns: " + ", ".join(missing)
        )

    # PRESERVE MEAL TYPE FROM CSV
    if "Meal Type" not in data.columns:
        data["Meal Type"] = "Not specified"

    else:
        data["Meal Type"] = (
            data["Meal Type"]
            .fillna("Not specified")
            .astype(str)
            .str.strip()
            .replace("", "Not specified")
        )

        # Standardize meal names
        meal_mapping = {
            "breakfast": "Breakfast",
            "lunch": "Lunch",
            "snacks": "Snacks",
            "snack": "Snacks",
            "dinner": "Dinner"
        }

        data["Meal Type"] = data["Meal Type"].apply(
            lambda x: meal_mapping.get(x.lower(), x)
            if x != "Not specified" else x
        )

    # Keep all required columns and Meal Type
    data = data[
        INPUT_COLUMNS + ["Meal Type"]
    ].copy()

    data["Date"] = pd.to_datetime(
        data["Date"], errors="coerce"
    ).dt.date

    data["Food Item"] = (
        data["Food Item"].astype("string").str.strip()
    )

    for column in NUMERIC_COLUMNS:
        data[column] = pd.to_numeric(
            data[column], errors="coerce"
        )

    error = validate_input_data(data)

    if error:
        raise ValueError(error)

    return calculate_values(data)


# =========================================================
# 5. SESSION DATA
# =========================================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user_role" not in st.session_state:
    st.session_state.user_role = None

if "food_data" not in st.session_state:
    st.session_state.food_data = load_data()

if "food_feedback" not in st.session_state:
    st.session_state.food_feedback = load_feedback()

if "feedback_success" not in st.session_state:
    st.session_state.feedback_success = False

if "reset_success" not in st.session_state:
    st.session_state.reset_success = False


# =========================================================
# 6. ROLE-BASED LOGIN
# =========================================================

if not st.session_state.logged_in:

    st.markdown("""
    <div class="hero">
        <h1>🍱 CanteenWise 2.0</h1>
        <p>SMART CANTEEN FOOD WASTE MONITORING,
        PREDICTION AND PREVENTION SYSTEM</p>
        <p>Monitor • Predict • Prevent • Donate • Save</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("## 🔐 Welcome! Select Your Role")

    role_choice = st.radio(
        "Login as",
        ["Manager", "Staff", "Student"],
        horizontal=True
    )

    password = ""

    if role_choice == "Manager":
        password = st.text_input(
            "Manager Password",
            type="password"
        )

    if st.button("🚀 Login", use_container_width=True):

        if role_choice == "Manager":
            if password == "1234":
                st.session_state.logged_in = True
                st.session_state.user_role = "Manager"
                st.rerun()
            else:
                st.error("Incorrect manager password!")

        else:
            st.session_state.logged_in = True
            st.session_state.user_role = role_choice
            st.rerun()

    st.stop()

user_role = st.session_state.user_role


# =========================================================
# 7. SIDEBAR AND RESET FUNCTION
# =========================================================

st.sidebar.markdown("## 👤 User Account")
st.sidebar.success(f"Logged in as: {user_role}")

if st.sidebar.button("🚪 Logout", use_container_width=True):
    st.session_state.logged_in = False
    st.session_state.user_role = None
    st.rerun()

if user_role == "Manager":

    st.sidebar.divider()
    st.sidebar.markdown("### 🧹 Presentation Settings")

    if st.sidebar.button(
        "Reset All Previous Entries",
        use_container_width=True
    ):

        if FILE_NAME.exists():
            FILE_NAME.unlink()

        if FEEDBACK_FILE.exists():
            FEEDBACK_FILE.unlink()

        st.session_state.food_data = empty_data()
        st.session_state.food_feedback = empty_feedback()

        st.cache_data.clear()

        st.session_state.reset_success = True
        st.rerun()

if st.session_state.reset_success:
    st.sidebar.success("All previous entries cleared!")
    st.session_state.reset_success = False


# =========================================================
# 8. WEBSITE HEADER
# =========================================================

st.markdown("""
<div class="hero">
    <h1>🍱 CanteenWise 2.0</h1>
    <p>SMART CANTEEN FOOD WASTE MONITORING,
    PREDICTION AND PREVENTION SYSTEM</p>
    <p>Monitor • Predict • Prevent • Donate • Save</p>
</div>
""", unsafe_allow_html=True)


# =========================================================
# 9. ALERT SOUND
# =========================================================

def create_alert_sound():

    sample_rate = 44100
    duration = 0.5
    frequency = 850

    audio = io.BytesIO()

    with wave.open(audio, "wb") as wav:

        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)

        frames = []

        for i in range(int(sample_rate * duration)):

            value = int(
                14000 * math.sin(
                    2 * math.pi * frequency * i / sample_rate
                )
            )

            frames.append(struct.pack("<h", value))

        wav.writeframes(b"".join(frames))

    return base64.b64encode(audio.getvalue()).decode()


def play_alert_sound():

    sound = create_alert_sound()

    audio_html = f"""
    <audio autoplay>
        <source src="data:audio/wav;base64,{sound}"
        type="audio/wav">
    </audio>
    """

    st.components.v1.html(audio_html, height=0)


# =========================================================
# 10. DASHBOARD FUNCTIONS
# =========================================================

def get_totals(data):

    if data.empty:
        return {
            "prepared": 0,
            "served": 0,
            "donated": 0,
            "wasted": 0,
            "loss": 0,
            "percentage": 0
        }

    prepared = data["Prepared (kg)"].sum()
    served = data["Served (kg)"].sum()
    donated = data["Donated (kg)"].sum()
    wasted = data["Wasted (kg)"].sum()
    loss = data["Financial Loss"].sum()

    percentage = wasted / prepared * 100 if prepared > 0 else 0

    return {
        "prepared": prepared,
        "served": served,
        "donated": donated,
        "wasted": wasted,
        "loss": loss,
        "percentage": percentage
    }


def show_metrics(data):

    values = get_totals(data)

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("🍲 Food Prepared", f"{values['prepared']:.1f} kg")
    c2.metric("🍽️ Food Served", f"{values['served']:.1f} kg")
    c3.metric("🤝 Food Donated", f"{values['donated']:.1f} kg")
    c4.metric("🗑️ Food Wasted", f"{values['wasted']:.1f} kg")

    c5, c6, c7 = st.columns(3)

    c5.metric("Waste Percentage", f"{values['percentage']:.1f}%")
    c6.metric("Financial Loss", f"₹{values['loss']:,.2f}")
    c7.metric("Total Records", len(data))


def waste_status(percentage):

    if percentage > 20:
        st.error(f"🚨 CRITICAL! Food waste is {percentage:.1f}%.")

    elif percentage > 10:
        st.warning(f"⚠️ WARNING! Food waste is {percentage:.1f}%.")

    else:
        st.success(f"✅ GOOD! Food waste is {percentage:.1f}%.")


# =========================================================
# 11. ROLE-BASED NAVIGATION
# =========================================================

pages = [
    "🏠 Overview",
    "✍️ Food Entry",
    "📂 CSV Upload",
    "📊 Waste Analytics",
    "🔮 Prediction & Planner",
    "🤝 Food Rescue",
    "🚨 Smart Alerts",
    "🌱 Impact Report",
    "💬 Food Feedback"
]

if user_role == "Manager":
    available_pages = pages
else:
    available_pages = ["💬 Food Feedback"]

selected_page = st.radio(
    "Navigation",
    available_pages,
    horizontal=True,
    label_visibility="collapsed"
)

st.divider()

df = st.session_state.food_data.copy()
totals = get_totals(df)


# =========================================================
# 12. OVERVIEW DASHBOARD
# =========================================================

if selected_page == "🏠 Overview":

    st.subheader("📊 Canteen Performance Dashboard")

    if df.empty:

        st.info(
            "No food records available. Add a record or upload a CSV."
        )

    else:

        show_metrics(df)

        st.markdown("### 🚦 Current Waste Status")
        waste_status(totals["percentage"])

        col1, col2 = st.columns(2)

        with col1:

            st.markdown("#### Food Usage")

            usage = pd.Series({
                "Served": totals["served"],
                "Donated": totals["donated"],
                "Wasted": totals["wasted"]
            })

            st.bar_chart(usage, color="#218653")

        with col2:

            st.markdown("#### Top Wasted Food")

            food_waste = (
                df.groupby("Food Item")["Wasted (kg)"]
                .sum()
                .sort_values(ascending=False)
                .head(5)
            )

            st.bar_chart(food_waste, color="#65a978")

        st.markdown("### 💡 Important Insight")

        food_waste_all = df.groupby("Food Item")["Wasted (kg)"].sum()

        if not food_waste_all.empty:

            worst_food = food_waste_all.idxmax()

            st.info(
                f"{worst_food} is the most wasted food "
                f"with {food_waste_all.max():.2f} kg."
            )

        st.markdown("### Recent Food Records")

        st.dataframe(
            df.sort_values("Date", ascending=False).head(10),
            use_container_width=True,
            hide_index=True
        )


# =========================================================
# 13. MANUAL FOOD ENTRY
# =========================================================

elif selected_page == "✍️ Food Entry":

    st.subheader("✍️ Add Food Record")

    st.write(
        "Enter daily food preparation and consumption details."
    )

    with st.form("food_entry_form"):

        col1, col2 = st.columns(2)

        with col1:

            record_date = st.date_input(
                "Date",
                value=date.today()
            )

            meal = st.selectbox(
                "Meal Type",
                MEALS
            )

            food = st.text_input(
                "Food Item",
                placeholder="Example: Vegetable Rice"
            )

            prepared = st.number_input(
                "Food Prepared (kg)",
                min_value=0.1,
                value=10.0,
                step=0.5
            )

        with col2:

            served = st.number_input(
                "Food Served (kg)",
                min_value=0.0,
                value=7.0,
                step=0.5
            )

            donated = st.number_input(
                "Food Donated (kg)",
                min_value=0.0,
                value=0.0,
                step=0.5
            )

            cost = st.number_input(
                "Preparation Cost Per Kg (₹)",
                min_value=0.0,
                value=50.0,
                step=5.0
            )

        submit = st.form_submit_button(
            "💾 Save Food Record",
            use_container_width=True
        )

    if submit:

        if not food.strip():

            st.error("Enter a food item name.")

        elif served + donated > prepared:

            st.error(
                "Served and donated quantity cannot exceed prepared quantity."
            )

        else:

            new_record = pd.DataFrame([{
                "Date": record_date,
                "Meal Type": meal,
                "Food Item": food.strip().title(),
                "Prepared (kg)": prepared,
                "Served (kg)": served,
                "Donated (kg)": donated,
                "Cost Per Kg": cost
            }])

            new_record = calculate_values(new_record)

            updated = pd.concat(
                [df, new_record],
                ignore_index=True
            )

            st.session_state.food_data = updated
            save_data(updated)

            st.success("Food record saved successfully!")
            st.rerun()

    st.divider()

    st.markdown("### 🧮 Calculation Method")

    st.markdown("""
    - **Wasted Food** = Prepared − Served − Donated
    - **Waste Percentage** = (Wasted Food ÷ Prepared Food) × 100
    - **Financial Loss** = Wasted Food × Preparation Cost Per Kg
    """)


# =========================================================
# 14. CSV UPLOAD AND DOWNLOAD
# =========================================================

elif selected_page == "📂 CSV Upload":

    st.subheader("📂 Upload Food Records")

    st.write(
        "Upload your CSV file. The system preserves your Meal Type "
        "column and calculates waste and financial loss automatically."
    )

    st.info(
        "Required columns: Date, Food Item, Prepared (kg), "
        "Served (kg), Donated (kg), Cost Per Kg. "
        "Meal Type is optional."
    )

    uploaded_file = st.file_uploader(
        "Choose your food records CSV file",
        type=["csv"]
    )

    if uploaded_file is not None:

        try:

            uploaded_data = pd.read_csv(uploaded_file)

            st.success("CSV file loaded. Preview your input data below.")

            st.dataframe(
                uploaded_data.head(10),
                use_container_width=True
            )

            if st.button("📥 Import and Calculate Records"):

                imported = prepare_uploaded_csv(uploaded_data)

                combined = pd.concat(
                    [df, imported],
                    ignore_index=True
                )

                combined = combined.drop_duplicates(
                    subset=[
                        "Date", "Meal Type", "Food Item",
                        "Prepared (kg)", "Served (kg)",
                        "Donated (kg)", "Cost Per Kg"
                    ]
                )

                st.session_state.food_data = combined

                save_data(combined)

                st.success(
                    "Records imported successfully! Meal Types have been preserved."
                )

                st.rerun()

        except Exception as error:

            st.error(f"CSV upload problem: {error}")

    st.divider()

    st.subheader("⬇️ Download Processed Records")

    st.download_button(
        "Download Processed Food Records CSV",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name="canteen_food_records_processed.csv",
        mime="text/csv",
        disabled=df.empty
    )

    if not df.empty:

        st.markdown("### Complete Processed Dataset")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )


# =========================================================
# 15. WASTE ANALYTICS
# =========================================================

elif selected_page == "📊 Waste Analytics":

    st.subheader("📊 Detailed Waste Analysis")

    if df.empty:

        st.info("Add food records first.")

    else:

        show_metrics(df)

        st.divider()

        col1, col2 = st.columns(2)

        with col1:

            st.markdown("### Food-wise Waste")

            food_waste = (
                df.groupby("Food Item")["Wasted (kg)"]
                .sum()
                .sort_values(ascending=False)
            )

            st.bar_chart(food_waste, color="#218653")

        with col2:

            st.markdown("### Meal-wise Waste")

            meal_waste = (
                df.groupby("Meal Type")["Wasted (kg)"]
                .sum()
                .sort_values(ascending=False)
            )

            st.bar_chart(meal_waste, color="#65a978")

        st.markdown("### 📅 Daily Waste Trend")

        daily = (
            df.groupby("Date")["Wasted (kg)"]
            .sum()
            .sort_index()
        )

        st.line_chart(daily, color="#168354")

        st.markdown("### 📆 Waste Pattern Heatmap")

        heat_data = df.copy()

        heat_data["Weekday"] = pd.to_datetime(
            heat_data["Date"]
        ).dt.day_name()

        weekday_order = [
            "Monday", "Tuesday", "Wednesday",
            "Thursday", "Friday", "Saturday", "Sunday"
        ]

        heatmap = heat_data.pivot_table(
            index="Weekday",
            columns="Meal Type",
            values="Wasted (kg)",
            aggfunc="sum",
            fill_value=0
        )

        heatmap = heatmap.reindex(
            weekday_order
        ).fillna(0)

        st.dataframe(
            heatmap.style.background_gradient(
                cmap="Greens"
            ).format("{:.2f}"),
            use_container_width=True
        )

        st.markdown("### 💰 Financial Loss by Food")

        loss_by_food = (
            df.groupby("Food Item")["Financial Loss"]
            .sum()
            .sort_values(ascending=False)
        )

        st.bar_chart(loss_by_food, color="#218653")


# =========================================================
# 16. PREDICTION AND PREPARATION PLANNER
# =========================================================

elif selected_page == "🔮 Prediction & Planner":

    st.subheader("🔮 Smart Food Waste Prediction")

    st.write(
        "The system uses recent historical averages to estimate "
        "future food waste and suggest preparation quantities."
    )

    if df.empty:

        st.info("Add food records to generate predictions.")

    else:

        food_items = sorted(
            df["Food Item"].dropna().unique()
        )

        if not food_items:

            st.info("No food items are available.")

        else:

            selected_food = st.selectbox(
                "Select Food Item",
                food_items
            )

            history = df[
                df["Food Item"] == selected_food
            ].sort_values("Date")

            recent = history.tail(5)

            predicted_waste = recent["Wasted (kg)"].mean()
            average_served = recent["Served (kg)"].mean()
            average_prepared = recent["Prepared (kg)"].mean()
            average_percentage = recent["Waste Percentage"].mean()

            recommended = average_served * 1.05

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Predicted Waste",
                f"{predicted_waste:.2f} kg"
            )

            c2.metric(
                "Historical Average Waste",
                f"{predicted_waste:.2f} kg"
            )

            c3.metric(
                "Average Waste Rate",
                f"{average_percentage:.1f}%"
            )

            st.divider()

            st.markdown("### 🍲 Preparation Recommendation")

            p1, p2 = st.columns(2)

            p1.metric(
                "Recommended Preparation",
                f"{recommended:.2f} kg"
            )

            p2.metric(
                "Historical Preparation",
                f"{average_prepared:.2f} kg"
            )

            if recommended < average_prepared:

                st.success(
                    f"Suggestion: Reduce preparation of {selected_food} "
                    f"by approximately {average_prepared - recommended:.2f} kg."
                )

            else:

                st.info(
                    "The recommended quantity is close to or above "
                    "the historical preparation."
                )

            st.markdown("### 📈 Historical Food Pattern")

            chart = history.tail(10).set_index("Date")[
                [
                    "Prepared (kg)",
                    "Served (kg)",
                    "Wasted (kg)"
                ]
            ]

            st.line_chart(chart)

            st.info(
                f"Based on the latest {len(recent)} records for {selected_food}."
            )

            with st.expander("How does this estimate work?"):

                st.write("""
                1. Select a food item.
                2. The website finds its previous records.
                3. It uses the latest five records.
                4. It calculates average food waste and served quantity.
                5. Recommended preparation is average served quantity plus 5%.

                This is a historical-average estimate, not a machine-learning model.
                """)


# =========================================================
# 17. FOOD RESCUE AND DONATION
# =========================================================

elif selected_page == "🤝 Food Rescue":

    st.subheader("🤝 Surplus Food Rescue Centre")

    st.write(
        "Monitor food recorded as donated instead of discarded."
    )

    if df.empty:

        st.info("No records available.")

    else:

        donated_total = df["Donated (kg)"].sum()
        wasted_total = df["Wasted (kg)"].sum()
        prepared_total = df["Prepared (kg)"].sum()

        c1, c2, c3 = st.columns(3)

        c1.metric("Food Donated", f"{donated_total:.2f} kg")
        c2.metric("Food Wasted", f"{wasted_total:.2f} kg")
        c3.metric("Food Prepared", f"{prepared_total:.2f} kg")

        if donated_total > 0:

            st.success(
                f"Great! {donated_total:.2f} kg of food has been recorded as donated."
            )

        else:

            st.warning("No donations recorded yet.")

        st.markdown("### Donation by Food Item")

        donation_chart = (
            df.groupby("Food Item")["Donated (kg)"]
            .sum()
            .sort_values(ascending=False)
        )

        st.bar_chart(donation_chart, color="#218653")

        st.markdown("### Donation Records")

        donations = df[
            df["Donated (kg)"] > 0
        ][
            ["Date", "Meal Type", "Food Item", "Donated (kg)"]
        ]

        if donations.empty:

            st.info("Donation records will appear here.")

        else:

            st.dataframe(
                donations,
                use_container_width=True,
                hide_index=True
            )

        st.caption(
            "This section tracks donated quantities. It does not arrange "
            "collection or verify food safety."
        )


# =========================================================
# 18. SMART ALERT CENTRE
# =========================================================

elif selected_page == "🚨 Smart Alerts":

    st.subheader("🚨 Smart Alert Centre")

    warning_limit = st.slider(
        "Warning Threshold (%)",
        min_value=1,
        max_value=30,
        value=10
    )

    critical_limit = st.slider(
        "Critical Threshold (%)",
        min_value=5,
        max_value=60,
        value=20
    )

    if critical_limit <= warning_limit:

        st.warning(
            "Critical threshold must be higher than warning threshold."
        )

    elif df.empty:

        st.info("Add food records to generate alerts.")

    else:

        overall = totals["percentage"]

        if overall >= critical_limit:

            st.error(
                f"🚨 CRITICAL ALERT! Overall food waste: {overall:.1f}%"
            )

            if st.button("🔊 Play Critical Alert"):
                play_alert_sound()

        elif overall >= warning_limit:

            st.warning(
                f"⚠️ WARNING! Overall food waste: {overall:.1f}%"
            )

        else:

            st.success(
                f"✅ NORMAL! Overall food waste: {overall:.1f}%"
            )

        st.divider()

        st.markdown("### Latest Food Record")

        latest = df.sort_values("Date").iloc[-1]
        latest_rate = latest["Waste Percentage"]

        st.write(f"Food: **{latest['Food Item']}**")
        st.write(f"Waste Percentage: **{latest_rate:.1f}%**")

        if latest_rate >= critical_limit:

            st.error("Latest record crossed the critical limit.")

            if st.button("🔔 Replay Alert Sound"):
                play_alert_sound()

        elif latest_rate >= warning_limit:

            st.warning("Latest record crossed the warning limit.")

        else:

            st.success("Latest record is within the selected limit.")

        st.markdown("### Food Items Needing Attention")

        item_waste = df.groupby("Food Item").agg({
            "Wasted (kg)": "sum",
            "Prepared (kg)": "sum"
        })

        item_waste["Waste Percentage"] = (
            item_waste["Wasted (kg)"]
            / item_waste["Prepared (kg)"].replace(0, float("nan"))
        ) * 100

        attention = item_waste[
            item_waste["Waste Percentage"] >= warning_limit
        ]

        if attention.empty:

            st.success(
                "No food items crossed the warning threshold."
            )

        else:

            st.dataframe(
                attention,
                use_container_width=True
            )


# =========================================================
# 19. ENVIRONMENTAL AND FINANCIAL IMPACT
# =========================================================

elif selected_page == "🌱 Impact Report":

    st.subheader("🌱 Green Canteen Impact Report")

    if df.empty:

        st.info("Add food records to calculate the impact.")

    else:

        prepared_total = totals["prepared"]
        waste_rate = totals["percentage"]

        donation_rate = (
            totals["donated"] / prepared_total * 100
            if prepared_total > 0 else 0
        )

        waste_score = max(0, 100 - waste_rate * 2)
        donation_score = min(100, donation_rate * 10)

        green_score = round(
            0.70 * waste_score + 0.30 * donation_score
        )

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "🌿 Green Canteen Score",
            f"{green_score}/100"
        )

        c2.metric(
            "Food Donated",
            f"{totals['donated']:.2f} kg"
        )

        c3.metric(
            "Financial Loss",
            f"₹{totals['loss']:,.2f}"
        )

        st.progress(green_score / 100)

        if green_score >= 80:

            st.success(
                "Excellent! Your canteen is performing well."
            )

        elif green_score >= 60:

            st.info(
                "Good progress! More waste reduction is possible."
            )

        else:

            st.warning(
                "Your canteen needs improvement in food waste reduction."
            )

        st.divider()

        st.markdown("### 💰 Money Saving Calculator")

        reduction = st.slider(
            "Target waste reduction (%)",
            min_value=5,
            max_value=80,
            value=20,
            step=5
        )

        food_saved = totals["wasted"] * reduction / 100

        average_cost = (
            (df["Prepared (kg)"] * df["Cost Per Kg"]).sum()
            / prepared_total
            if prepared_total > 0 else 0
        )

        money_saved = food_saved * average_cost

        s1, s2 = st.columns(2)

        s1.metric(
            "Potential Food Saved",
            f"{food_saved:.2f} kg"
        )

        s2.metric(
            "Potential Money Saved",
            f"₹{money_saved:,.2f}"
        )

        st.caption(
            "Savings are estimates based on the selected reduction "
            "target and weighted average preparation cost."
        )

        st.divider()

        st.markdown("### 📋 Impact Summary")

        impact = pd.DataFrame({
            "Measure": [
                "Food Prepared",
                "Food Served",
                "Food Donated",
                "Food Wasted",
                "Financial Loss"
            ],
            "Value": [
                f"{totals['prepared']:.2f} kg",
                f"{totals['served']:.2f} kg",
                f"{totals['donated']:.2f} kg",
                f"{totals['wasted']:.2f} kg",
                f"₹{totals['loss']:.2f}"
            ]
        })

        st.dataframe(
            impact,
            use_container_width=True,
            hide_index=True
        )

        st.info(
            "Green Canteen Score is an educational score calculated "
            "using waste and donation data. It is not an official certification."
        )


# =========================================================
# 20. FOOD FEEDBACK AND SATISFACTION ANALYSIS
# =========================================================

elif selected_page == "💬 Food Feedback":

    st.subheader("💬 Food Feedback & Satisfaction Analysis")

    feedback_df = st.session_state.food_feedback.copy()

    # -----------------------------------------------------
    # STUDENT AND STAFF FEEDBACK FORM
    # -----------------------------------------------------

    if user_role in ["Student", "Staff"]:

        st.write(
            "Share your experience about the food served in the canteen."
        )

        if df.empty:

            st.info(
                "No food items are available yet. "
                "Please check again after the manager adds food records."
            )

        else:

            available_foods = sorted(
                df["Food Item"].dropna().astype(str).unique().tolist()
            )

            with st.form("food_feedback_form"):

                st.info(
                    f"Your feedback will be recorded as: {user_role}"
                )

                feedback_food = st.selectbox(
                    "Select the food you ate",
                    available_foods
                )

                rating = st.select_slider(
                    "How would you rate this food?",
                    options=[1, 2, 3, 4, 5],
                    value=4,
                    format_func=lambda value: {
                        1: "1 - Very Poor",
                        2: "2 - Poor",
                        3: "3 - Average",
                        4: "4 - Good",
                        5: "5 - Excellent"
                    }[value]
                )

                comments = st.text_area(
                    "Additional comments (optional)",
                    placeholder="Example: Too spicy, less salt, very tasty..."
                )

                feedback_submit = st.form_submit_button(
                    "📨 Submit Feedback",
                    use_container_width=True
                )

            if feedback_submit:

                now = datetime.now()

                new_feedback = pd.DataFrame([{
                    "Submitted At": now.strftime("%Y-%m-%d %H:%M:%S"),
                    "Date": now.strftime("%Y-%m-%d"),
                    "Time": now.strftime("%I:%M:%S %p"),
                    "Respondent Type": user_role,
                    "Food Item": feedback_food,
                    "Rating": int(rating),
                    "Comments": comments.strip()
                }])

                updated_feedback = pd.concat(
                    [feedback_df, new_feedback],
                    ignore_index=True
                )

                st.session_state.food_feedback = updated_feedback

                save_feedback(updated_feedback)

                st.session_state.feedback_success = True

                st.rerun()

        if st.session_state.feedback_success:

            st.success(
                "🎉 Thank you! Your feedback has been submitted successfully."
            )

            st.session_state.feedback_success = False

    # -----------------------------------------------------
    # MANAGER SATISFACTION ANALYSIS ONLY
    # -----------------------------------------------------

    if user_role == "Manager":

        st.write(
            "This dashboard displays aggregated food satisfaction "
            "analysis based on student and staff ratings."
        )

        st.markdown("### 📊 Manager Satisfaction Dashboard")

        feedback_df = st.session_state.food_feedback.copy()

        if feedback_df.empty:

            st.info(
                "No feedback has been submitted yet. "
                "Satisfaction analysis will appear after students or staff submit feedback."
            )

        else:

            feedback_df["Rating"] = pd.to_numeric(
                feedback_df["Rating"], errors="coerce"
            )

            feedback_df = feedback_df.dropna(
                subset=["Rating", "Food Item"]
            )

            total_feedback = len(feedback_df)

            overall_rating = feedback_df["Rating"].mean()

            student_count = (
                feedback_df["Respondent Type"] == "Student"
            ).sum()

            staff_count = (
                feedback_df["Respondent Type"] == "Staff"
            ).sum()

            m1, m2, m3, m4 = st.columns(4)

            m1.metric(
                "Total Feedback",
                total_feedback
            )

            m2.metric(
                "Overall Satisfaction",
                f"{overall_rating:.1f}/5"
            )

            m3.metric(
                "Student Responses",
                int(student_count)
            )

            m4.metric(
                "Staff Responses",
                int(staff_count)
            )

            food_ratings = (
                feedback_df.groupby("Food Item")
                .agg(
                    Average_Rating=("Rating", "mean"),
                    Number_of_Ratings=("Rating", "count")
                )
                .sort_values("Average_Rating")
            )

            st.markdown("#### ⭐ Average Rating by Food Item")

            st.bar_chart(
                food_ratings["Average_Rating"],
                color="#218653"
            )

            display_ratings = food_ratings.rename(columns={
                "Average_Rating": "Average Rating (out of 5)",
                "Number_of_Ratings": "Number of Ratings"
            }).copy()

            display_ratings["Average Rating (out of 5)"] = (
                display_ratings["Average Rating (out of 5)"].round(2)
            )

            st.dataframe(
                display_ratings,
                use_container_width=True
            )

            st.markdown("#### 📊 Rating Distribution")

            rating_distribution = (
                feedback_df["Rating"]
                .value_counts()
                .sort_index()
            )

            st.bar_chart(
                rating_distribution,
                color="#65a978"
            )

            st.markdown("#### 👥 Student and Staff Satisfaction")

            role_ratings = (
                feedback_df.groupby("Respondent Type")["Rating"]
                .mean()
                .round(2)
            )

            st.bar_chart(
                role_ratings,
                color="#218653"
            )

            st.markdown("#### 💡 Manager Recommendations")

            for item, row in food_ratings.iterrows():

                avg_rating = row["Average_Rating"]
                rating_count = int(row["Number_of_Ratings"])

                if rating_count < 3:

                    st.info(
                        f"**{item}:** Only {rating_count} rating(s) received. "
                        "Collect more feedback before changing preparation quantity."
                    )

                elif avg_rating < 2.5:

                    st.warning(
                        f"**{item}:** Low satisfaction ({avg_rating:.1f}/5). "
                        "Review the recipe and monitor actual waste."
                    )

                elif avg_rating < 3.5:

                    st.info(
                        f"**{item}:** Average satisfaction ({avg_rating:.1f}/5). "
                        "Review food quality and monitor future ratings."
                    )

                else:

                    st.success(
                        f"**{item}:** Good satisfaction ({avg_rating:.1f}/5). "
                        "Continue monitoring demand and maintain food quality."
                    )

            st.markdown("#### 🔎 Feedback Compared with Waste Records")

            if not df.empty:

                waste_by_food = (
                    df.groupby("Food Item")
                    .agg(
                        Average_Prepared=("Prepared (kg)", "mean"),
                        Average_Served=("Served (kg)", "mean"),
                        Average_Wasted=("Wasted (kg)", "mean")
                    )
                )

                comparison = food_ratings.join(
                    waste_by_food,
                    how="left"
                )

                comparison = comparison.rename(columns={
                    "Average_Rating": "Average Rating",
                    "Number_of_Ratings": "Number of Ratings",
                    "Average_Prepared": "Average Prepared (kg)",
                    "Average_Served": "Average Served (kg)",
                    "Average_Wasted": "Average Wasted (kg)"
                })

                st.dataframe(
                    comparison.round(2),
                    use_container_width=True
                )

        st.caption(
            "Only aggregated satisfaction analysis is displayed to the manager. "
            "Individual feedback comments and respondent-level records are kept private."
        )


# =========================================================
# 21. WEBSITE FOOTER
# =========================================================

st.divider()

st.markdown("""
<center>
    🍱 <b>CanteenWise 2.0</b>
    <p>Smart Food Waste Monitoring, Prediction and Prevention System</p>
    <p>Python | Pandas | Streamlit</p>
</center>
""", unsafe_allow_html=True)
