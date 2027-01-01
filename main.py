import os
import json
import time
import requests
from google import genai
from gradio_client import Client

def generate_story():
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    prompt = (
        "اكتب قصة دينية قصيرة وممتعة للأطفال تحمل عبرة أخلاقية (حوالي 45 كلمة بالعربية المشكولة). "
        "أعد الإجابة بصيغة JSON فقط بدون أي نص إضافي كالتالي: "
        '{"title": "عنوان القصة", "story": "نص القصة", "video_prompt": "3D Pixar animation style, cute cartoon characters, vibrant colors, child friendly, cinematic lighting, smooth motion, [وصف المشهد بالإنجليزية]"}'
    )
    response = client.models.generate_content(
        model="gemini-2.5-flash", contents=prompt
    )
    clean_json = (
        response.text.strip().removeprefix("```json").removesuffix("```").strip()
    )
    return json.loads(clean_json)

def generate_ai_video(video_prompt):
    hf_client = Client("Wan-AI/Wan2.1", hf_token=os.environ.get("HF_TOKEN"))
    result = hf_client.predict(
        prompt=video_prompt,
        api_name="/predict"
    )
    return result[0] if isinstance(result, (list, tuple)) else result

def upload_temp_video(video_path):
    with open(video_path, "rb") as f:
        res = requests.post("https://tmpfiles.org/api/v1/upload", files={"file": f}, timeout=120)
    raw_url = res.json()["data"]["url"]
    return raw_url.replace("tmpfiles.org/", "tmpfiles.org/dl/")

def render_cloud_video(video_url, arabic_text):
    headers = {"x-api-key": os.environ["JSON2VIDEO_API_KEY"], "Content-Type": "application/json"}
    payload = {
        "resolution": "vertical",
        "quality": "high",
        "scenes": [
            {
                "elements": [
                    {"type": "video", "src": video_url, "resize": "cover"},
                    {"type": "voice", "text": arabic_text, "voice": "ar-EG-SalmaNeural"}
                ]
            }
        ]
    }
    res = requests.post("https://api.json2video.com/v2/movies", json=payload, headers=headers, timeout=60)
    project_id = res.json()["project"]
    while True:
        status_res = requests.get(f"https://api.json2video.com/v2/movies?project={project_id}", headers=headers, timeout=60)
        movie_data = status_res.json().get("movie", {})
        if movie_data.get("status") == "done":
            return movie_data["url"]
        elif movie_data.get("status") == "error":
            raise RuntimeError(f"JSON2Video Error: {movie_data}")
        time.sleep(10)

def publish_to_facebook(final_video_url, title, story):
    page_id = os.environ["FB_PAGE_ID"]
    access_token = os.environ["FB_ACCESS_TOKEN"]
    url = f"https://graph-video.facebook.com/v21.0/{page_id}/videos"
    data = {
        "file_url": final_video_url,
        "title": title,
        "description": f"{title}\n\n{story}\n\n#قصص_اطفال #قصص_دينية #عبرة",
        "access_token": access_token
    }
    res = requests.post(url, data=data, timeout=120)
    print("Facebook Publish Result:", res.json())

def main():
    story_data = generate_story()
    local_ai_video = generate_ai_video(story_data["video_prompt"])
    temp_video_url = upload_temp_video(local_ai_video)
    final_video_url = render_cloud_video(temp_video_url, story_data["story"])
    publish_to_facebook(final_video_url, story_data["title"], story_data["story"])

if __name__ == "__main__":
    main()
