import requests
import pandas as pd
import time
from tqdm import tqdm

# Load Excel
df_input = pd.read_excel("/content/searchparam.xlsx")
df_input.columns = df_input.columns.str.strip()

# Column name = UDISE
codes = df_input["UDISE"].astype(str).str.strip().tolist()

SEARCH_URL = "https://kys.udiseplus.gov.in/webapp/api/search-schools?searchType=3&searchParam={}"
TEACHER_URL = "https://kys.udiseplus.gov.in/webapp/api/school-statistics/enrolment-teacher?schoolId={}"

def get_teacher_data(school_id, retries=2, delay=3):
    url = TEACHER_URL.format(school_id)
    for attempt in range(retries):
        try:
            response = requests.get(url, timeout=20)
            if response.status_code == 200:
                data = response.json()
                return data.get("data", {})
        except Exception as e:
            print(f"Error fetching teacher data for {school_id}: {e}")
        time.sleep(delay)
    return {}

all_records = []

for code in tqdm(codes, desc="Processing schools"):
    try:
        response = requests.get(SEARCH_URL.format(code), timeout=20)
        data = response.json()

        content = data.get("data", {}).get("content", [])

        if not content:
            continue

        s = content[0]
        school_id = s.get("schoolId")

        if not school_id:
            continue

        t_data = get_teacher_data(school_id)

        record = {
            "udise_code": code,
            "school_id": school_id,
            "school_name": s.get("schoolName"),
            "state": s.get("stateName"),
            "district": s.get("districtName"),
            "block": s.get("blockName"),
            "village": s.get("villageName"),
            "category": s.get("schCatDesc"),
            "management": s.get("schMgmtDesc"),
            "class_from": s.get("classFrm"),
            "class_to": s.get("classTo"),
            "status": s.get("schoolStatusName"),
            "last_modified_time": s.get("lastmodifiedTime"),
            "session_year": s.get("sessionYear"),
            "latitude": s.get("latitude"),
            "longitude": s.get("longitude"),

            "total_students": t_data.get("totalCount"),
            "boys": t_data.get("totalBoy"),
            "girls": t_data.get("totalGirl"),
            "total_teachers": (t_data.get("totalTeacherCon", 0) or 0) + (t_data.get("totalTeacherReg", 0) or 0),
            "male_teachers": t_data.get("totalTeacherMale"),
            "female_teachers": t_data.get("totalTeacherFemale"),
        }

        all_records.append(record)
        time.sleep(0.3)

    except Exception as e:
        print(f"Error for {code}: {e}")

# Save output
df = pd.DataFrame(all_records)
df.to_excel("UDISE_Teacher_Data.xlsx", index=False)

print("✅ Done! Data saved to UDISE_Teacher_Data.xlsx")