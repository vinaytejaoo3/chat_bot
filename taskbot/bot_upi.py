import streamlit as st
import datetime

# -------------------------------
# Sample Data
# -------------------------------
services = [
    {"name": "Haircut", "duration": "30 mins", "price": "₹300"},
    {"name": "Spa", "duration": "60 mins", "price": "₹1000"},
    {"name": "Massage", "duration": "90 mins", "price": "₹1200"},
    {"name": "Facial", "duration": "45 mins", "price": "₹800"},
]

slots = {
    "morning": ["09:00 AM", "10:00 AM", "11:00 AM"],
    "afternoon": ["12:00 PM", "01:00 PM", "02:00 PM"],
    "evening": ["05:00 PM", "06:00 PM", "07:00 PM"]
}

# -------------------------------
# Initialize session states
# -------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

if "command" not in st.session_state:
    st.session_state.command = None
if "selected_service" not in st.session_state:
    st.session_state.selected_service = None
if "selected_service_details" not in st.session_state:
    st.session_state.selected_service_details = None
if "selected_date" not in st.session_state:
    st.session_state.selected_date = None
if "selected_time_period" not in st.session_state:
    st.session_state.selected_time_period = None
if "bookings" not in st.session_state:
    st.session_state.bookings = []
if "slot_tracker" not in st.session_state:
    st.session_state.slot_tracker = {}  # {(service, date, slot): "booked"}

st.title("🤖 Jusbook AI Chatbot")

# -------------------------------
# Helpers
# -------------------------------
def is_slot_available(service, date, time):
    key = (service, str(date), time)
    return key not in st.session_state.slot_tracker

def book_slot(service, details, date, time):
    key = (service, str(date), time)
    st.session_state.slot_tracker[key] = "booked"
    booking = f"{service} ({details['duration']}, {details['price']}) on {date} at {time}"
    st.session_state.bookings.append(booking)
    return booking

def count_available_slots(service, date, period):
    return sum(1 for t in slots[period] if is_slot_available(service, date, t))

# -------------------------------
# Render Chat History
# -------------------------------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# -------------------------------
# Chat Input
# -------------------------------
if user_input := st.chat_input("💬 Type your message..."):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": user_input})
    user_text = user_input.strip().lower()

    response = ""

    # Step 0: Greeting commands
    if user_text in ["services", "slots", "contact", "upcoming", "broadcast"]:
        st.session_state.command = user_text
        if user_text == "services":
            response = "📋 Type `viewservices` to see all services OR `bookslot` to make a booking."
        elif user_text == "slots":
            response = "🕒 General Slots:\n"
            for period, slot_list in slots.items():
                response += f"- **{period.capitalize()}**: {', '.join(slot_list)}\n"
        elif user_text == "broadcast":
            today = datetime.date.today()
            response = "📢 Slot Broadcast (today):\n"
            for s in services:
                response += f"**{s['name']}**\n"
                for period in slots.keys():
                    left = count_available_slots(s["name"], today, period)
                    response += f"- {period.capitalize()}: {left} slots left\n"
        elif user_text == "contact":
            response = "📍 Jusbook AI Salon\n📱 +91 98765 43210\n✉️ support@jusbook.ai"
        elif user_text == "upcoming":
            if st.session_state.bookings:
                response = "📅 Your Upcoming Bookings:\n"
                for i, b in enumerate(st.session_state.bookings, 1):
                    response += f"{i}. {b}\n"
                response += "\nTo cancel, type: `cancel 1` (for first booking)"
            else:
                response = "⚠️ No upcoming bookings yet."

    # Step 1: View Services
    elif user_text == "viewservices" and st.session_state.command == "services":
        response = "💇 Available Services:\n"
        for s in services:
            response += f"- **{s['name']}** — ⏱ {s['duration']} — 💰 {s['price']}\n"
        response += "\n(Type `services` to go back)"

    # Step 2: Book Slot → Ask Service
    elif user_text == "bookslot" and st.session_state.command == "services":
        st.session_state.command = "bookslot"
        response = "🔍 Choose a service to book:\n"
        response += ", ".join([s["name"] for s in services])

    # Step 3: Service Selection
    elif st.session_state.command == "bookslot" and not st.session_state.selected_service:
        match = next((s for s in services if s["name"].lower() == user_text), None)
        if match:
            st.session_state.selected_service = match["name"]
            st.session_state.selected_service_details = match
            response = f"✅ You selected {match['name']} — ⏱ {match['duration']} — 💰 {match['price']}\n\n📅 Please enter a date in `YYYY-MM-DD` format."
        else:
            response = "❌ Invalid service. Please type one of: " + ", ".join([s["name"] for s in services])

    # Step 4: Date Selection
    elif st.session_state.selected_service and not st.session_state.selected_date:
        try:
            date_value = datetime.datetime.strptime(user_input, "%Y-%m-%d").date()
            st.session_state.selected_date = date_value
            response = f"✅ Date selected: {date_value.strftime('%d %B %Y')}\n\n🕒 Now choose a time period: morning / afternoon / evening"
        except:
            response = "📅 Please enter a valid date in YYYY-MM-DD format."

    # Step 5: Period Selection
    elif st.session_state.selected_service and not st.session_state.selected_time_period:
        if user_text in slots.keys():
            left = count_available_slots(st.session_state.selected_service, st.session_state.selected_date, user_text)
            if left > 0:
                st.session_state.selected_time_period = user_text
                available = [t for t in slots[user_text] if is_slot_available(st.session_state.selected_service, st.session_state.selected_date, t)]
                response = f"✅ You chose {user_text.capitalize()}.\n\nAvailable slots: {', '.join(available)}\n\nType the exact time to confirm."
            else:
                response = f"❌ No slots left in {user_text.capitalize()}."
        else:
            response = "Please type: morning / afternoon / evening"

    # Step 6: Slot Selection
    elif st.session_state.selected_service and st.session_state.selected_time_period:
        chosen_slots = slots[st.session_state.selected_time_period]
        if user_input in chosen_slots:
            if is_slot_available(st.session_state.selected_service, st.session_state.selected_date, user_input):
                booking = book_slot(
                    st.session_state.selected_service,
                    st.session_state.selected_service_details,
                    st.session_state.selected_date,
                    user_input,
                )
                response = f"🎉 Booking confirmed: {booking}\n\n(Type `upcoming` to see bookings)"
                # reset
                st.session_state.selected_service = None
                st.session_state.selected_service_details = None
                st.session_state.selected_date = None
                st.session_state.selected_time_period = None
                st.session_state.command = "services"
            else:
                response = f"❌ Slot {user_input} already filled."
        else:
            response = f"Please type a valid slot: {', '.join(chosen_slots)}"

    # Step 7: Cancel Booking
    elif user_text.startswith("cancel"):
        try:
            idx = int(user_text.split()[1]) - 1
            if 0 <= idx < len(st.session_state.bookings):
                cancelled = st.session_state.bookings.pop(idx)
                response = f"❌ Booking cancelled: {cancelled}"
            else:
                response = "⚠️ Invalid booking number."
        except:
            response = "Usage: cancel <number> (e.g., cancel 1)"

    else:
        response = "🤔 Sorry, I didn’t understand that. Try typing `services`, `slots`, or `upcoming`."

    # Add assistant message
    st.session_state.messages.append({"role": "assistant", "content": response})
    st.rerun()
