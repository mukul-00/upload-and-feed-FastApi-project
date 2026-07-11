import streamlit as st
import requests
import base64
import urllib.parse

st.set_page_config(page_title="Simple Social", page_icon="🚀", layout="wide")

API_URL = "http://localhost:8000"

if "token" not in st.session_state:
    st.session_state.token = None

if "user" not in st.session_state:
    st.session_state.user = None

if "message" not in st.session_state:
    st.session_state.message = None


def get_headers():
    if st.session_state.token:
        return {"Authorization": f"Bearer {st.session_state.token}"}
    return {}


def show_message():
    if st.session_state.message:
        message_type, text = st.session_state.message

        if message_type == "success":
            st.success(text)
        else:
            st.error(text)

        st.session_state.message = None


def login_page():
    st.title("🚀 Welcome to Simple Social")
    st.write("Login or create an account to continue.")

    email = st.text_input("Email")
    password = st.text_input("Password", type="password")

    if not email or not password:
        st.info("Enter your email and password above.")
        return

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Login", type="primary", use_container_width=True):
            try:
                response = requests.post(
                    f"{API_URL}/auth/jwt/login",
                    data={"username": email, "password": password},
                    timeout=10
                )

                if response.status_code == 200:
                    st.session_state.token = response.json()["access_token"]

                    user_response = requests.get(
                        f"{API_URL}/users/me",
                        headers=get_headers(),
                        timeout=10
                    )

                    if user_response.status_code == 200:
                        st.session_state.user = user_response.json()
                        st.rerun()

                    st.session_state.token = None
                    st.error("Failed to get user information.")
                else:
                    st.error("Invalid email or password.")

            except requests.RequestException:
                st.error("Could not connect to the server.")

    with col2:
        if st.button("Sign Up", use_container_width=True):
            try:
                response = requests.post(
                    f"{API_URL}/auth/register",
                    json={"email": email, "password": password},
                    timeout=10
                )

                if response.status_code == 201:
                    st.success("Account created successfully. You can log in now.")
                else:
                    try:
                        detail = response.json().get("detail", "Registration failed.")
                    except ValueError:
                        detail = "Registration failed."

                    st.error(detail)

            except requests.RequestException:
                st.error("Could not connect to the server.")


def upload_page():
    st.title("📸 Share Something")

    show_message()

    uploaded_file = st.file_uploader(
        "Choose media",
        type=["png", "jpg", "jpeg", "mp4", "avi", "mov", "mkv", "webm"]
    )

    caption = st.text_area(
        "Caption",
        placeholder="What's on your mind?"
    )

    if uploaded_file and st.button("Share", type="primary"):
        with st.spinner("Uploading..."):
            try:
                files = {
                    "file": (
                        uploaded_file.name,
                        uploaded_file.getvalue(),
                        uploaded_file.type
                    )
                }

                response = requests.post(
                    f"{API_URL}/upload",
                    files=files,
                    data={"caption": caption},
                    headers=get_headers(),
                    timeout=60
                )

                if response.status_code == 200:
                    st.session_state.message = ("success", "Posted successfully! 🎉")
                    st.rerun()
                else:
                    st.error("Upload failed.")

            except requests.RequestException:
                st.error("Could not connect to the server.")


def encode_text_for_overlay(text):
    if not text:
        return ""

    encoded = base64.b64encode(text.encode("utf-8")).decode("utf-8")
    return urllib.parse.quote(encoded)


def create_transformed_url(original_url, transformation_params="", caption=None):
    if caption:
        encoded_caption = encode_text_for_overlay(caption)
        transformation_params = (
            f"l-text,ie-{encoded_caption},ly-N20,lx-20,"
            f"fs-40,co-white,bg-000000A0,l-end"
        )

    if not transformation_params:
        return original_url

    parts = original_url.split("/")

    if len(parts) < 5:
        return original_url

    base_url = "/".join(parts[:4])
    file_path = "/".join(parts[4:])

    return f"{base_url}/tr:{transformation_params}/{file_path}"


def delete_post(post_id):
    try:
        response = requests.delete(
            f"{API_URL}/post/{post_id}",
            headers=get_headers(),
            timeout=10
        )

        if response.status_code == 200:
            st.session_state.message = ("success", "Post deleted successfully.")
            st.rerun()

        st.error("Failed to delete post.")

    except requests.RequestException:
        st.error("Could not connect to the server.")


def feed_page():
    st.title("🏠 Feed")

    show_message()

    try:
        response = requests.get(
            f"{API_URL}/feed",
            headers=get_headers(),
            timeout=10
        )
    except requests.RequestException:
        st.error("Could not connect to the server.")
        return

    if response.status_code != 200:
        st.error("Failed to load feed.")
        return

    posts = response.json().get("posts", [])

    if not posts:
        st.info("No posts yet. Be the first to share something!")
        return

    for post in posts:
        st.markdown("---")

        col1, col2 = st.columns([5, 1])

        with col1:
            created_date = post["create_at"][:10]
            st.markdown(f"**{post['email']}** · {created_date}")

        with col2:
            if post.get("is_owner"):
                if st.button("🗑️", key=f"delete_{post['id']}", help="Delete post"):
                    delete_post(post["id"])

        caption = post.get("caption", "")
        media_url = post["url"]

        if media_url.startswith("/"):
            media_url = f"{API_URL}{media_url}"

        if post["file_type"] == "image":
            st.image(media_url, width=500)

        else:
            st.video(media_url, width=500)

        if caption:
            st.caption(caption)


if st.session_state.user is None:
    login_page()

else:
    st.sidebar.title(f"👋 Hi, {st.session_state.user['email']}")

    if st.sidebar.button("Logout", use_container_width=True):
        st.session_state.user = None
        st.session_state.token = None
        st.rerun()

    st.sidebar.markdown("---")

    page = st.sidebar.radio(
        "Navigate",
        ["🏠 Feed", "📸 Upload"]
    )

    if page == "🏠 Feed":
        feed_page()
    else:
        upload_page()