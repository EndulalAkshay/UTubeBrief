import streamlit as st
from dotenv import load_dotenv
import os
from google import genai
from youtube_transcript_api import YouTubeTranscriptApi
from urllib.parse import urlparse, parse_qs

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    st.error("Google API key not found in .env file")
    st.stop()

client = genai.Client(api_key=api_key)

prompt = """
You are a YouTube video summarizer.
Summarize the given video transcript in 250 words.
Provide important information in bullet points
and include key takeaways.
"""

# Extract YouTube video ID
def get_video_id(url):
    parsed = urlparse(url)

    if parsed.hostname == "youtu.be":
        return parsed.path.strip("/")

    if parsed.hostname in ["www.youtube.com", "youtube.com", "m.youtube.com"]:
        return parse_qs(parsed.query).get("v", [None])[0]

    return None


# Extract transcript from YouTube
def extract_transcript_details(video_id):
    api = YouTubeTranscriptApi()
    transcript_data = api.fetch(video_id)

    transcript = " ".join(
        item.text for item in transcript_data
    )

    return transcript


# Generate summary using Gemini
def generate_gemini_content(transcript_text, prompt):
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt + "\n\n" + transcript_text
    )

    return response.text


# Streamlit user interface
st.set_page_config(
    page_title="UTubeBrief",
    page_icon="🎬"
)

st.title("🎬 UTubeBrief")
st.subheader("AI-Powered YouTube Video Summarizer")

youtube_link = st.text_input("Enter YouTube Video Link:")

video_id = None

if youtube_link:
    video_id = get_video_id(youtube_link)

    if video_id:
        st.image(
            f"https://img.youtube.com/vi/{video_id}/0.jpg",
            width="stretch"
        )
    else:
        st.error("Please enter a valid YouTube URL.")

if st.button("Generate Summary"):

    if not video_id:
        st.warning("Please enter a valid YouTube video link.")

    else:
        try:
            with st.spinner("Generating AI summary..."):

                transcript_text = extract_transcript_details(video_id)

                summary = generate_gemini_content(
                    transcript_text, prompt
                )

                st.markdown("## 📝 Video Summary")
                st.markdown(summary)

                st.download_button(
                    label="Download Summary",
                    data=summary,
                    file_name="summary.txt",
                    mime="text/plain"
                )

        except Exception as e:
            st.error(f"Error: {e}")
