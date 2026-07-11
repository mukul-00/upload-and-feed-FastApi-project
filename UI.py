import streamlit as st
import requests
import base64
import urllib.parse

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(
    page_title="Simple Social",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

API_URL = "http://localhost:8000"

# -----------------------------
# CUSTOM CSS
# -----------------------------
st.markdown("""
<style>

.main .block-container{
    max-width:900px;
    padding-top:2rem;
    padding-bottom:2rem;
}

section[data-testid="stSidebar"]{
    background:#111827;
}

section[data-testid="stSidebar"] *{
    color:white;
}

div[data-testid="stButton"] button{
    width:100%;
    border-radius:12px;
    height:46px;
    border:none;
    font-weight:bold;
}

textarea{
    border-radius:12px;
}

.stTextInput input{
    border-radius:10px;
}

.post-card{
    background:white;
    padding:18px;
    border-radius:18px;
    box-shadow:0 3px 12px rgba(0,0,0,.12);
    margin-bottom:30px;
}

.user-name{
    font-size:18px;
    font-weight:bold;
}

.date{
    color:gray;
    font-size:13px;
}

.caption{
    font-size:16px;
    padding-top:8px;
}

.login-box{
    background:white;
    padding:40px;
    border-radius:18px;
    box-shadow:0 3px 12px rgba(0,0,0,.15);
}

.title{
    text-align:center;
    font-size:40px;
    font-weight:bold;
    margin-bottom:5px;
}

.subtitle{
    text-align:center;
    color:gray;
    margin-bottom:30px;
}

</style>
""", unsafe_allow_html=True)

# -----------------------------
# SESSION STATE
# -----------------------------
if "token" not in st.session_state:
    st.session_state.token = None

if "user" not in st.session_state:
    st.session_state.user = None

if "message" not in st.session_state:
    st.session_state.message = None


# -----------------------------
# HELPERS
# -----------------------------
def get_headers():

    if st.session_state.token:
        return {
            "Authorization":
            f"Bearer {st.session_state.token}"
        }

    return {}


def show_message():

    if st.session_state.message:

        msg_type, text = st.session_state.message

        if msg_type == "success":
            st.success(text)

        else:
            st.error(text)

        st.session_state.message = None


def encode_text_for_overlay(text):

    if not text:
        return ""

    encoded = base64.b64encode(
        text.encode("utf-8")
    ).decode("utf-8")

    return urllib.parse.quote(encoded)


def create_transformed_url(
        original_url,
        transformation_params="",
        caption=None
):

    if caption:

        encoded_caption = encode_text_for_overlay(caption)

        transformation_params = (
            f"l-text,ie-{encoded_caption},"
            "ly-N20,lx-20,"
            "fs-40,"
            "co-white,"
            "bg-000000A0,"
            "l-end"
        )

    if not transformation_params:
        return original_url

    parts = original_url.split("/")

    if len(parts) < 5:
        return original_url

    base_url = "/".join(parts[:4])

    file_path = "/".join(parts[4:])

    return f"{base_url}/tr:{transformation_params}/{file_path}"


# -----------------------------
# LOGIN PAGE
# -----------------------------
def login_page():

    left, center, right = st.columns([1,2,1])

    with center:

        st.markdown(
            "<div class='login-box'>",
            unsafe_allow_html=True
        )

        st.markdown(
            "<div class='title'>🚀 Simple Social</div>",
            unsafe_allow_html=True
        )

        st.markdown(
            "<div class='subtitle'>Share photos and videos with friends</div>",
            unsafe_allow_html=True
        )

        email = st.text_input(
            "Email"
        )

        password = st.text_input(
            "Password",
            type="password"
        )

        st.write("")

        col1,col2 = st.columns(2)

        with col1:

            if st.button(
                "Login",
                type="primary"
            ):

                try:

                    response = requests.post(
                        f"{API_URL}/auth/jwt/login",
                        data={
                            "username":email,
                            "password":password
                        },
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

                        st.error("Failed to fetch user.")

                    else:

                        st.error("Invalid credentials.")

                except requests.RequestException:

                    st.error("Cannot connect to server.")

        with col2:

            if st.button("Create Account"):

                try:

                    response = requests.post(
                        f"{API_URL}/auth/register",
                        json={
                            "email":email,
                            "password":password
                        },
                        timeout=10
                    )

                    if response.status_code == 201:

                        st.success("Account created.")

                    else:

                        st.error("Registration failed.")

                except requests.RequestException:

                    st.error("Cannot connect to server.")

        st.markdown("</div>", unsafe_allow_html=True)

# -----------------------------
# DELETE POST
# -----------------------------
def delete_post(post_id):

    try:

        response = requests.delete(
            f"{API_URL}/post/{post_id}",
            headers=get_headers(),
            timeout=10
        )

        if response.status_code == 200:

            st.session_state.message = (
                "success",
                "Post deleted successfully."
            )

            st.rerun()

        else:

            st.error("Failed to delete post.")

    except requests.RequestException:

        st.error("Could not connect to server.")



# -----------------------------
# UPLOAD PAGE
# -----------------------------
def upload_page():

    st.title("📸 Create New Post")

    show_message()

    uploaded_file = st.file_uploader(
        "Choose Image or Video",
        type=[
            "png",
            "jpg",
            "jpeg",
            "mp4",
            "mov",
            "avi",
            "mkv",
            "webm"
        ]
    )

    if uploaded_file:

        st.markdown("### Preview")

        if uploaded_file.type.startswith("image"):

            st.image(
                uploaded_file,
                use_container_width=True
            )

        else:

            st.video(uploaded_file)

    caption = st.text_area(
        "Caption",
        placeholder="Write something..."
    )

    st.write("")

    if uploaded_file:

        if st.button(
            "🚀 Share Post",
            type="primary"
        ):

            with st.spinner("Uploading..."):

                try:

                    files = {
                        "file":(
                            uploaded_file.name,
                            uploaded_file.getvalue(),
                            uploaded_file.type
                        )
                    }

                    response = requests.post(
                        f"{API_URL}/upload",
                        files=files,
                        data={
                            "caption":caption
                        },
                        headers=get_headers(),
                        timeout=60
                    )

                    if response.status_code == 200:

                        st.session_state.message = (
                            "success",
                            "Post uploaded successfully 🎉"
                        )

                        st.rerun()

                    else:

                        st.error("Upload failed.")

                except requests.RequestException:

                    st.error("Cannot connect to server.")



# -----------------------------
# FEED PAGE
# -----------------------------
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

        st.error("Cannot connect to server.")
        return


    if response.status_code != 200:

        st.error("Failed to load feed.")
        return


    posts = response.json().get(
        "posts",
        []
    )


    if not posts:

        st.info(
            "No posts yet."
        )

        return


    for post in posts:

        with st.container(border=True):

            col1, col2 = st.columns(
                [8,1]
            )

            with col1:

                st.markdown(
                    f"""
                    <div class="user-name">
                        👤 {post["email"]}
                    </div>

                    <div class="date">
                        📅 {post["create_at"][:10]}
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            with col2:

                if post.get("is_owner"):

                    if st.button(
                        "🗑️",
                        key=f"delete_{post['id']}"
                    ):

                        delete_post(
                            post["id"]
                        )

            st.write("")

            media_url = post["url"]

            if media_url.startswith("/"):

                media_url = (
                    API_URL +
                    media_url
                )

            if post["file_type"] == "image":

                st.image(
                    media_url,
                    use_container_width=True
                )

            else:

                st.video(
                    media_url
                )

            caption = post.get(
                "caption",
                ""
            )

            if caption:

                st.markdown(
                    f"""
                    <div class="caption">
                        💬 {caption}
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            st.write("")

# -----------------------------
# MAIN APPLICATION
# -----------------------------
if st.session_state.user is None:

    login_page()

else:

    # -----------------------------
    # SIDEBAR
    # -----------------------------
    with st.sidebar:

        st.markdown("# 🚀 Simple Social")

        st.write("")

        st.success(
            f"👋 Welcome\n\n{st.session_state.user['email']}"
        )

        st.write("---")

        page = st.radio(
            "Navigation",
            [
                "🏠 Feed",
                "📸 Upload"
            ]
        )

        st.write("---")

        if st.button(
            "🚪 Logout",
            use_container_width=True
        ):

            st.session_state.user = None
            st.session_state.token = None
            st.session_state.message = None

            st.rerun()

    # -----------------------------
    # MAIN PAGE
    # -----------------------------
    if page == "🏠 Feed":

        feed_page()

    else:

        upload_page()