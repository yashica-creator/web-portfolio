import streamlit as st

# -------------------------------------------------
# PAGE SETTINGS
# -------------------------------------------------
st.set_page_config(
    page_title="MediCase AI",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -------------------------------------------------
# SOFT CLINICAL THEME
# -------------------------------------------------
st.markdown("""
<style>
    .stApp {
        background-color: #F7F8F6;
        color: #24323D;
    }

    [data-testid="stSidebar"] {
        background-color: #E8F0EF;
        border-right: 1px solid #D5E1DF;
    }

    [data-testid="stSidebar"] * {
        color: #24323D;
    }

    h1, h2, h3 {
        color: #244C5A !important;
    }

    div.stButton > button,
    div.stFormSubmitButton > button {
        background-color: #4F7C78;
        color: #FFFFFF;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 0.55rem 1rem;
    }

    div.stButton > button:hover,
    div.stFormSubmitButton > button:hover {
        background-color: #3D635F;
        color: #FFFFFF;
        border: none;
    }

    div[data-baseweb="input"] > div,
    div[data-baseweb="textarea"] > div {
        background-color: #FFFFFF;
        border-color: #B8CBC8;
        color: #24323D;
    }

    input, textarea {
        color: #24323D !important;
        background-color: #FFFFFF !important;
    }

    input::placeholder,
    textarea::placeholder {
        color: #7B8B93 !important;
        opacity: 1;
    }

    .block-container {
        padding-top: 2.5rem;
        padding-bottom: 2rem;
        max-width: 1100px;
    }
</style>
""", unsafe_allow_html=True)

# -------------------------------------------------
# SESSION STATE
# -------------------------------------------------
if "step" not in st.session_state:
    st.session_state.step = 1

if "patient_profile" not in st.session_state:
    st.session_state.patient_profile = {}

if "chief_complaint" not in st.session_state:
    st.session_state.chief_complaint = ""

if "case_details" not in st.session_state:
    st.session_state.case_details = {}

# -------------------------------------------------
# HELPER FUNCTIONS
# -------------------------------------------------
def move_to_step(next_step):
    st.session_state.step = next_step
    st.rerun()

def start_new_case():
    st.session_state.step = 1
    st.session_state.patient_profile = {}
    st.session_state.chief_complaint = ""
    st.session_state.case_details = {}
    st.rerun()

def is_pain_related(complaint):
    pain_words = [
        "pain", "headache", "ache", "aching", "sore",
        "burning", "cramp", "cramps", "discomfort"
    ]
    complaint = complaint.lower()
    return any(word in complaint for word in pain_words)

# -------------------------------------------------
# SIDEBAR
# -------------------------------------------------
with st.sidebar:
    st.title("MediCase AI")
    st.caption("Clinical intake prototype")

    st.divider()

    st.subheader("Safety notice")
    st.write(
        "This tool collects details for a healthcare professional. "
        "It does not diagnose illnesses, prescribe medicine, or replace emergency care."
    )

    st.divider()

    st.subheader("Current progress")
    progress_value = (st.session_state.step - 1) / 3
    st.progress(progress_value)

    steps = [
        "1. Patient profile",
        "2. Main concern",
        "3. Follow-up questions",
        "4. Case summary"
    ]

    for index, item in enumerate(steps, start=1):
        if index < st.session_state.step:
            st.write(f"Completed: {item}")
        elif index == st.session_state.step:
            st.markdown(f"**Current: {item}**")
        else:
            st.write(item)

    st.divider()

    if st.button("Start a new case"):
        start_new_case()

# -------------------------------------------------
# HEADER
# -------------------------------------------------
st.title("MediCase AI")
st.caption(
    "A multilingual patient case-taking assistant for doctor-ready consultation summaries."
)

st.info(
    "For emergencies or severe symptoms, seek urgent medical care immediately. "
    "This prototype collects information only."
)

# -------------------------------------------------
# STEP 1: PATIENT PROFILE
# -------------------------------------------------
if st.session_state.step == 1:
    st.header("Patient Profile")
    st.write("Enter the patient’s basic details before beginning the case-taking process.")

    with st.form("patient_profile_form"):
        col1, col2 = st.columns(2)

        with col1:
            name = st.text_input("Full name *", placeholder="Example: Rahul Sharma")

            age = st.number_input(
                "Age *",
                min_value=0,
                max_value=120,
                value=18,
                step=1
            )

            language = st.selectbox(
                "Preferred language",
                ["English", "Hindi", "Hinglish"]
            )

        with col2:
            allergies = st.text_input(
                "Known allergies",
                placeholder="Example: Penicillin, peanuts, or None"
            )

            medications = st.text_input(
                "Current medications",
                placeholder="Example: Amlodipine or None"
            )

            conditions = st.text_input(
                "Known medical conditions",
                placeholder="Example: Hypertension, asthma, or None"
            )

        submitted = st.form_submit_button("Continue to main concern")

    if submitted:
        if name.strip() == "":
            st.error("Please enter the patient’s full name.")
        else:
            st.session_state.patient_profile = {
                "name": name.strip(),
                "age": age,
                "language": language,
                "allergies": allergies.strip() if allergies.strip() else "None reported",
                "medications": medications.strip() if medications.strip() else "None reported",
                "conditions": conditions.strip() if conditions.strip() else "None reported"
            }
            move_to_step(2)

# -------------------------------------------------
# STEP 2: MAIN CONCERN
# -------------------------------------------------
elif st.session_state.step == 2:
    patient = st.session_state.patient_profile

    st.header("Main Health Concern")
    st.write(f"Hello, **{patient['name']}**. Describe the main health concern in your own words.")
    st.caption(f"Selected language: {patient['language']}")

    complaint = st.text_area(
        "What brings you here today? *",
        placeholder="Example: I have been vomiting since this morning.",
        height=130
    )

    left_col, right_col = st.columns([1, 3])

    with left_col:
        if st.button("Back to profile"):
            move_to_step(1)

    with right_col:
        if st.button("Start case-taking"):
            if complaint.strip() == "":
                st.error("Please describe the main health concern before continuing.")
            else:
                st.session_state.chief_complaint = complaint.strip()
                move_to_step(3)

# -------------------------------------------------
# STEP 3: FOLLOW-UP QUESTIONS
# -------------------------------------------------
elif st.session_state.step == 3:
    patient = st.session_state.patient_profile
    complaint = st.session_state.chief_complaint
    pain_related = is_pain_related(complaint)

    st.header("Follow-up Questions")
    st.write(f"**Patient:** {patient['name']}")
    st.write(f"**Main concern:** {complaint}")
    st.caption("These questions adapt to the patient’s stated concern.")

    if st.button("Back to main concern"):
        move_to_step(2)

    with st.form("follow_up_form"):
        st.subheader("1. Timing and progression")

        onset = st.text_input(
            "When did this problem begin? *",
            placeholder="Example: This morning, two days ago, or last week"
        )

        progression = st.selectbox(
            "Since it began, how has it changed?",
            [
                "About the same",
                "Getting better",
                "Getting worse",
                "Comes and goes"
            ]
        )

        frequency = st.text_input(
            "How often is this happening?",
            placeholder="Example: Three times today, continuously, or once every evening"
        )

        if pain_related:
            st.subheader("2. Pain details")

            pain_type = st.text_input(
                "How would you describe the pain?",
                placeholder="Example: Sharp, dull, burning, cramping, throbbing"
            )

            pain_location = st.text_input(
                "Where do you feel the pain most?",
                placeholder="Example: Forehead, chest, lower abdomen"
            )

            severity = st.slider(
                "How severe is the pain? (1 = mild, 10 = severe)",
                min_value=1,
                max_value=10,
                value=5
            )
        else:
            st.subheader("2. Impact and pattern")

            impact = st.selectbox(
                "How much is this affecting normal activities?",
                [
                    "Not affecting normal activities",
                    "Mildly affecting normal activities",
                    "Moderately affecting normal activities",
                    "Severely affecting normal activities"
                ]
            )

            triggers = st.text_input(
                "Do you notice anything that makes it better or worse?",
                placeholder="Example: Worse after eating, better with rest, or not sure"
            )

        st.subheader("3. Associated symptoms")

        associated_symptoms = st.text_area(
            "Are there any other symptoms?",
            placeholder="Example: Fever, dizziness, weakness, cough, diarrhoea, breathing difficulty, or none"
        )

        st.subheader("4. Additional information")

        additional_info = st.text_area(
            "Is there anything else the doctor should know?",
            placeholder="Example: I had a similar problem last month."
        )

        submitted = st.form_submit_button("Save answers and view summary")

    if submitted:
        if onset.strip() == "":
            st.error("Please tell us when the problem began.")
        else:
            st.session_state.case_details = {
                "onset": onset.strip(),
                "progression": progression,
                "frequency": frequency.strip() if frequency.strip() else "Not specified",
                "associated_symptoms": (
                    associated_symptoms.strip()
                    if associated_symptoms.strip()
                    else "None reported"
                ),
                "additional_info": (
                    additional_info.strip()
                    if additional_info.strip()
                    else "None reported"
                ),
                "pain_related": pain_related
            }

            if pain_related:
                st.session_state.case_details["pain_type"] = (
                    pain_type.strip() if pain_type.strip() else "Not specified"
                )
                st.session_state.case_details["pain_location"] = (
                    pain_location.strip() if pain_location.strip() else "Not specified"
                )
                st.session_state.case_details["severity"] = severity
            else:
                st.session_state.case_details["impact"] = impact
                st.session_state.case_details["triggers"] = (
                    triggers.strip() if triggers.strip() else "Not specified"
                )

            move_to_step(4)

# -------------------------------------------------
# STEP 4: CASE SUMMARY
# -------------------------------------------------
else:
    patient = st.session_state.patient_profile
    case = st.session_state.case_details

    st.header("Consultation-Ready Case Summary")
    st.caption("For review by a qualified healthcare professional.")

    if st.button("Back to follow-up questions"):
        move_to_step(3)

    st.subheader("Patient details")
    col1, col2, col3 = st.columns(3)
    col1.metric("Patient", patient["name"])
    col2.metric("Age", patient["age"])
    col3.metric("Language", patient["language"])

    st.divider()

    st.subheader("Presenting concern")
    st.write(f"**Chief complaint:** {st.session_state.chief_complaint}")
    st.write(f"**When it began:** {case['onset']}")
    st.write(f"**Progression:** {case['progression']}")
    st.write(f"**Frequency / pattern:** {case['frequency']}")

    if case["pain_related"]:
        st.write(f"**Pain description:** {case['pain_type']}")
        st.write(f"**Pain location:** {case['pain_location']}")
        st.write(f"**Pain severity:** {case['severity']} / 10")
    else:
        st.write(f"**Impact on normal activities:** {case['impact']}")
        st.write(f"**Better or worse with anything:** {case['triggers']}")

    st.write(f"**Associated symptoms:** {case['associated_symptoms']}")

    st.divider()

    st.subheader("Relevant health profile")
    st.write(f"**Known medical conditions:** {patient['conditions']}")
    st.write(f"**Current medications:** {patient['medications']}")
    st.write(f"**Allergies:** {patient['allergies']}")
    st.write(f"**Additional information:** {case['additional_info']}")

    st.divider()

    st.warning(
        "Clinical safety note: This is an intake summary, not a diagnosis. "
        "A qualified healthcare professional must review it and make all clinical decisions."
    )

    if st.button("Start a new patient case"):
        start_new_case()