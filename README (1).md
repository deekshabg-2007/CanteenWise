# CanteenWise

### Smart Food Waste Management System for Canteens

CanteenWise is a Python-based web application designed to help canteens monitor food preparation, consumption, wastage, donations, and feedback. It uses data analysis and interactive dashboards to support better food management and reduce unnecessary food waste.

---

##  Project Overview

Food wastage is a common problem in canteens. Preparing excess food can result in unnecessary waste and financial loss.

CanteenWise provides a simple and interactive platform where users can record food details, analyse waste patterns, monitor donations, and make informed food-planning decisions.

The application provides different access views for Managers, Staff, and Students.

---

##  Key Features

- **Role-Based Access:** Separate access for Manager, Staff, and Student.
- **Food Entry:** Record food items, meal types, prepared quantities, served quantities, donated    quantities, and costs.
- **CSV Upload and Download:** Import and export food records.
- **Interactive Dashboard:** View important canteen statistics and summaries.
- **Food Waste Analysis:** Analyse food consumption and wastage.
- **Food Planning:** Estimate future food requirements using historical records.
- **Food Donation Tracking:** Monitor donated food and food rescue activities.
- **Alert Notifications:** Waste-related alerts with an audio notification.
- **Impact Report:** Review food-saving and donation activities.
- **Feedback Management:** Collect student and staff feedback and provide feedback analysis for managers.

---

##  Technologies Used

| Technology | Purpose |
| Python | Core programming language |
| Streamlit | Interactive web application |
| HTML | Custom web content |
| CSS | Interface styling and layout |
| Pandas | Data processing and analysis |
| Python Libraries | File handling, calculations, audio alerts, and date/time operations |

---

## Manager Demo Login

For academic demonstration:

**Manager Password:** `1234`

**Security Note:** The manager password is currently written directly in the source code. Do not use this password for real users. Change it before public deployment and use secure password handling.

The role selection feature is intended for classroom demonstration and is not a production-grade authentication system.

---

##  Installation and Execution

### For macOS

**Step 1: Install Python**

Download and install Python from:

https://www.python.org/downloads/macos/

**Step 2: Download the Repository**

1. Open the CanteenWise GitHub repository.
2. Click the green **Code** button.
3. Select **Download ZIP**.
4. Extract the downloaded ZIP file.

**Step 3: Open Terminal**

Open Terminal on your Mac and navigate to the extracted project folder.

For example, if the folder is in Downloads:

```bash
cd ~/Downloads/CanteenWise
```

**Step 4: Create a Virtual Environment**

```bash
python3 -m venv venv
```

**Step 5: Activate the Virtual Environment**

```bash
source venv/bin/activate
```

**Step 6: Install Required Packages**

```bash
python -m pip install --upgrade pip
python -m pip install streamlit pandas
```

**Step 7: Run the Application**

```bash
python -m streamlit run canteen_design5.py
```

**Step 8: Open in Browser**

Open the following address if the browser does not launch automatically:

http://localhost:8501

### For Windows

**Step 1:** Install Python from https://www.python.org/downloads/

**Step 2:** Download and extract the GitHub repository.

**Step 3:** Open Command Prompt inside the extracted project folder.

**Step 4:** Run the following commands one by one:

```bash
py -m venv venv
venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install streamlit pandas
python -m streamlit run canteen_design5.py
```

**Step 5:** Open http://localhost:8501 in your browser.

---

##  Data Storage

CanteenWise uses CSV files to store food records and feedback.

The application may generate the following files when running:

- `canteen_food_records.csv` – Stores food-related records.
- `canteen_feedback.csv` – Stores feedback submitted by users.

**Note:** Keep backups of important records. Local CSV data may not persist on hosting platforms that use temporary storage.

---

## Food Prediction

The application estimates future food requirements using recent historical records. It uses a historical-average approach to support food planning and is not a machine-learning model.

---

## Project Objective

The main objective of CanteenWise is to reduce food wastage through data monitoring, analysis, food donation tracking, and better food planning.

---

##  Developed As

An academic project demonstrating the use of Python, Streamlit, and data analysis to address food waste management challenges in canteens.

---

## Conclusion

CanteenWise provides a simple and interactive approach to food waste management. By combining data analysis, dashboards, alerts, and feedback, it helps canteens make better decisions and work towards reducing food wastage.

