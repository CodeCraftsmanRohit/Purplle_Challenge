# 🚀 Project Summary in Hinglish (For Seniors/Interviews)

**Project Name:** Store Intelligence System (Purplle Tech Challenge 2026)

---

## 1. Challenge Kya Tha? (The Problem Statement)
Aaj kal online stores (like Amazon, Purplle website) pe sab kuch track hota hai - kitne log aaye, kya dekha, kitne logon ne khareeda (bounce rate, conversion rate). Lekin **offline physical stores** me ye sab track karna mushkil hota hai. 
Stores me CCTV cameras toh lage hote hain, par wo sirf security ke liye use hote hain ("dark data"). Purplle ka challenge tha ki in CCTV footages ko use karke smart analytics dashboard banaya jaye, bilkul waisa hi jaisa online websites ka hota hai.

## 2. Requirement Kya Thi? (What we had to build)
Hame ek end-to-end AI system banana tha jo:
1. **Video Analytics:** Store ke 5 alag-alag CCTV cameras ki videos process kare. Person ko detect kare aur track kare.
2. **Business Metrics:** Track kare ki kitne log entrance se aaye, kitne time store me ruke (dwell time), aur check-out counter tak kitne gaye.
3. **Data Merging:** CCTV ke data ko POS (Point of Sale / Billing) ke data ke sath merge kare, taaki actual **Conversion Rate** nikala ja sake.
4. **Multi-Store & AI:** Ek dashboard ho jahan alag-alag stores ka data dikhe, aur ek ChatGPT jaisa AI ho jisse store manager directly questions pooch sake (like "Aaj subah sale kam kyu hui?").

---

## 3. Maine/Humne Kya Banaya? (Our Solution & Implementation)
Humne ek **"Digital Twin"** (Store Intelligence System) banaya jo raw CCTV aur billing data ko real-time business insights me convert karta hai.

### Humari Approach (Kaise Kaam Karta Hai):
1. **AI Vision Pipeline (YOLOv8 & ByteTrack):** 
   - Humne YOLOv8 use karke video me logon ko detect kiya aur ByteTrack se unhe ek unique ID di. 
   - Humne CCTV frame ke upar "Digital Zones" (polygons) map kiye (jaise Entrance, Mid-floor, Checkout). Jab bhi koi person us zone me jata hai, system ek event log karta hai (e.g., `zone_entered`, `queue_completed`).
   
2. **Backend & Metrics Engine (FastAPI & Pandas):** 
   - FastAPI ka use karke 18+ fast APIs banayi.
   - Pandas aur SciPy ka use karke mathematical calculations ki - jaise footfall count, bounce rate (jo log 1 min me nikal gaye), aur 4-stage funnel (Entrance -> Browsed -> Checkout -> Purchased).
   - Saath hi POS (billing) CSV file ko footfall se merge karke **Revenue per Visitor** aur **Conversion Rate** nikala.

3. **Predictive Analytics:** 
   - Humara system sirf purana data nahi dikhata, balki predictions bhi deta hai. Example: Agle 1 ghante me kitna footfall expected hai, ya poore din ka conversion trend kaisa chal raha hai.

4. **Dashboard (Streamlit):**
   - Ek highly interactive UI banaya jahan user alag-alag stores (Brigade Road vs Mumbai) switch kar sakta hai. 
   - Store layout (map) pe click karne se wahi zone highlight ho jata hai.

5. **Generative AI Analyst (OpenAI GPT-4o-mini):**
   - Sabse bada wow factor! Humne backend ke saare metrics JSON me bundle karke OpenAI ko pass kiye. 
   - Result? Dashboard me ek **"Ask Your Store"** chatbot hai. Manager pooch sakta hai *"Kal subah billing counter pe kitna staff chahiye?"* aur GPT data ke basis pe turant answer deta hai. Saath me automatically ek "Store Health Report" bhi generate karta hai.

### Tech Stack Jo Maine Use Kiya:
- **Computer Vision:** YOLOv8, ByteTrack, OpenCV
- **Backend/Data:** Python, FastAPI, Pandas, SciPy
- **AI/LLM:** OpenAI API (GPT-4o-mini)
- **Frontend:** Streamlit, Plotly (graphs ke liye)

### Impact / Result:
Ab manager ko boring CCTV videos ya raw excel files nahi dekhni padti. Uske paas ek smart dashboard hai jo batata hai ki aaj store me 297 log aaye, 34% ne khareedari ki, aur kal subah 10 baje peak rush aane wala hai isliye 3 extra staff arrange kar lo. Ye system practically scalable hai multi-store retail chains ke liye.
