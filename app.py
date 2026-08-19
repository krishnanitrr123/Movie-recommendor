import time
import pickle
import streamlit as st
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="CineMatch | Movie Recommender",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# =========================================================
# CUSTOM CSS
# =========================================================

st.html("""
<style>

.stApp {
    background:
        radial-gradient(
            circle at 85% 0%,
            rgba(229, 9, 20, 0.14),
            transparent 28%
        ),
        radial-gradient(
            circle at 10% 10%,
            rgba(70, 70, 150, 0.10),
            transparent 25%
        ),
        #080808;

    color: white;
}

.block-container {
    max-width: 1400px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}


/* Hide Streamlit elements */

#MainMenu {
    visibility: hidden;
}

header {
    visibility: hidden;
}

footer {
    visibility: hidden;
}


/* =========================================================
   HERO
========================================================= */

.hero {
    text-align: center;
    padding: 55px 20px 40px;
}

.badge {
    display: inline-block;

    padding: 8px 18px;

    border-radius: 50px;

    background: rgba(229, 9, 20, 0.12);

    border: 1px solid rgba(229, 9, 20, 0.35);

    color: #ff5962;

    font-size: 12px;

    font-weight: 700;

    letter-spacing: 1px;

    margin-bottom: 20px;
}

.hero-title {
    font-size: 64px;

    font-weight: 850;

    line-height: 1;

    margin: 0;

    background:
        linear-gradient(
            90deg,
            #ffffff,
            #ff3944
        );

    -webkit-background-clip: text;

    -webkit-text-fill-color: transparent;
}

.hero-subtitle {
    color: #999999;

    font-size: 18px;

    margin-top: 18px;
}


/* =========================================================
   STAT CARDS
========================================================= */

.stat-card {
    background: rgba(255,255,255,0.045);

    border: 1px solid rgba(255,255,255,0.08);

    border-radius: 16px;

    padding: 20px;

    text-align: center;

    transition: 0.25s ease;
}

.stat-card:hover {
    transform: translateY(-3px);

    border-color:
        rgba(229,9,20,0.45);
}

.stat-number {
    font-size: 27px;

    font-weight: 800;

    color: white;
}

.stat-label {
    color: #777777;

    font-size: 12px;

    margin-top: 5px;
}


/* =========================================================
   SECTION TITLES
========================================================= */

.section-title {
    font-size: 26px;

    font-weight: 750;

    margin-top: 40px;

    margin-bottom: 16px;

    color: white;
}


/* =========================================================
   SELECTBOX
========================================================= */

div[data-baseweb="select"] > div {

    background-color: #151515 !important;

    border: 1px solid #333333 !important;

    border-radius: 12px !important;

    color: white !important;
}


/* =========================================================
   BUTTON
========================================================= */

.stButton > button {

    width: 100%;

    height: 52px;

    border-radius: 12px;

    border: none;

    background:
        linear-gradient(
            90deg,
            #e50914,
            #ff3541
        );

    color: white;

    font-size: 16px;

    font-weight: 750;

    transition: 0.2s ease;
}

.stButton > button:hover {

    transform: translateY(-2px);

    box-shadow:
        0 10px 30px
        rgba(229, 9, 20, 0.35);
}


/* =========================================================
   MOVIE TITLE
========================================================= */

.movie-title {

    color: white;

    font-size: 15px;

    font-weight: 700;

    line-height: 1.35;

    padding: 12px 5px 3px;
}


/* =========================================================
   SIMILARITY BADGE
========================================================= */

.similarity {

    display: inline-block;

    margin-top: 7px;

    padding: 5px 10px;

    border-radius: 20px;

    background:
        rgba(229, 9, 20, 0.12);

    color: #ff5962;

    font-size: 11px;

    font-weight: 650;
}


/* =========================================================
   POSTER PLACEHOLDER
========================================================= */

.poster-placeholder {

    height: 360px;

    background:
        linear-gradient(
            145deg,
            #171717,
            #0d0d0d
        );

    border-radius: 12px;

    display: flex;

    align-items: center;

    justify-content: center;

    flex-direction: column;

    color: #555555;

    font-size: 14px;

    text-align: center;
}

.poster-icon {

    font-size: 42px;

    margin-bottom: 10px;
}


/* =========================================================
   FOOTER
========================================================= */

.footer {

    text-align: center;

    color: #555555;

    font-size: 12px;

    margin-top: 70px;

    padding-top: 25px;

    border-top:
        1px solid #222222;
}

</style>
""")


# =========================================================
# LOAD DATA
# =========================================================

movies = pickle.load(
    open("movies.pkl", "rb")
)

recommendations = pickle.load(
    open("recommendations.pkl", "rb")
)


# =========================================================
# TMDB CONFIGURATION
# =========================================================

ACCESS_TOKEN = st.secrets["TMDB_ACCESS_TOKEN"]


# =========================================================
# STABLE HTTP SESSION
# =========================================================

session = requests.Session()

retry_strategy = Retry(
    total=3,
    connect=3,
    read=3,
    backoff_factor=1,

    status_forcelist=[
        429,
        500,
        502,
        503,
        504
    ],

    allowed_methods=["GET"]
)

adapter = HTTPAdapter(
    max_retries=retry_strategy
)

session.mount(
    "https://",
    adapter
)

session.mount(
    "http://",
    adapter
)


HEADERS = {
    "Authorization": f"Bearer {ACCESS_TOKEN}",
    "accept": "application/json"
}


# =========================================================
# FETCH MOVIE POSTER
# =========================================================

@st.cache_data(
    show_spinner=False,
    ttl=60 * 60 * 24
)
def fetch_poster(movie_id):

    try:

        movie_id = int(movie_id)

        url = (
            f"https://api.themoviedb.org/3/"
            f"movie/{movie_id}"
        )

        response = session.get(
            url,
            headers=HEADERS,
            timeout=(10, 30)
        )

        if response.status_code == 200:

            data = response.json()

            poster_path = data.get(
                "poster_path"
            )

            if poster_path:

                return (
                    "https://image.tmdb.org/t/p/w500"
                    + poster_path
                )

    except requests.exceptions.RequestException:

        pass

    except (ValueError, TypeError):

        pass

    return None


# =========================================================
# RECOMMEND MOVIES
# =========================================================

def recommend(movie):

    # Find selected movie index
    movie_index = movies[
        movies["title"] == movie
    ].index[0]


    # Get pre-calculated top 5 recommendations
    movie_list = recommendations[movie_index]


    recommended_movies = []

    recommended_posters = []

    recommended_scores = []


    for index, score in movie_list:

        # Movie ID
        movie_id = movies.iloc[index][
            "movie_id"
        ]


        # Movie title
        movie_title = movies.iloc[index][
            "title"
        ]


        # Store title
        recommended_movies.append(
            movie_title
        )


        # Store similarity score
        recommended_scores.append(
            round(score * 100, 1)
        )


        # Small delay between TMDB requests
        time.sleep(0.3)


        # Fetch poster
        poster = fetch_poster(
            movie_id
        )


        recommended_posters.append(
            poster
        )


    return (
        recommended_movies,
        recommended_posters,
        recommended_scores
    )


# =========================================================
# HERO SECTION
# =========================================================

st.html("""
<div class="hero">

    <div class="badge">
        🎬 CONTENT-BASED RECOMMENDATION
    </div>

    <h1 class="hero-title">
        CineMatch
    </h1>

    <p class="hero-subtitle">
        Discover movies similar to the ones you love.
    </p>

</div>
""")


# =========================================================
# STATISTICS
# =========================================================

col1, col2, col3 = st.columns(3)


with col1:

    st.html("""
    <div class="stat-card">

        <div class="stat-number">
            4,800+
        </div>

        <div class="stat-label">
            Movies
        </div>

    </div>
    """)


with col2:

    st.html("""
    <div class="stat-card">

        <div class="stat-number">
            5
        </div>

        <div class="stat-label">
            Recommendations
        </div>

    </div>
    """)


with col3:

    st.html("""
    <div class="stat-card">

        <div class="stat-number">
            AI
        </div>

        <div class="stat-label">
            Recommendation Engine
        </div>

    </div>
    """)


# =========================================================
# MOVIE SELECTOR
# =========================================================

st.html("""
<div class="section-title">
    🍿 What are you watching?
</div>
""")


selected_movie = st.selectbox(
    "Choose a movie",
    movies["title"].values,
    label_visibility="collapsed"
)


# =========================================================
# RECOMMEND BUTTON
# =========================================================

recommend_button = st.button(
    "✨ Find Similar Movies"
)


# =========================================================
# RECOMMENDATIONS
# =========================================================

if recommend_button:

    with st.spinner(
        "Finding movies you'll love..."
    ):

        (
            names,
            posters,
            scores
        ) = recommend(
            selected_movie
        )


    st.html("""
    <div class="section-title">
        🎞️ Recommended For You
    </div>
    """)


    cols = st.columns(5)


    for col, name, poster, score in zip(
        cols,
        names,
        posters,
        scores
    ):

        with col:

            # =========================================
            # POSTER
            # =========================================

            if poster:

                st.image(
                    poster,
                    use_container_width=True
                )

            else:

                st.html("""
                <div class="poster-placeholder">

                    <div class="poster-icon">
                        🎬
                    </div>

                    Poster unavailable

                </div>
                """)


            # =========================================
            # MOVIE TITLE
            # =========================================

            st.html(
                f"""
                <div class="movie-title">
                    {name}
                </div>

                <div class="similarity">
                    ✨ {score}% similarity
                </div>
                """
            )


# =========================================================
# FOOTER
# =========================================================

st.html("""
<div class="footer">

    Built with Python • Pandas • Scikit-learn •
    Streamlit • TMDB API

    <br><br>

    This product uses the TMDB API but is not endorsed
    or certified by TMDB.

</div>
""")