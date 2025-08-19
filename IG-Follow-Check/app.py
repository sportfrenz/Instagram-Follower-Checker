import zipfile, json, os
from flask import Flask, request, render_template
from tempfile import TemporaryDirectory

app = Flask(__name__)

def extract_followers(json_file):
    """followers_1.json is a list"""
    with open(json_file, encoding="utf-8") as f:
        data = json.load(f)
    users = []
    for entry in data:
        if "string_list_data" in entry:
            users.append(entry["string_list_data"][0]["value"])
    return users

def extract_following(json_file):
    """following.json is a dict with 'relationships_following'"""
    with open(json_file, encoding="utf-8") as f:
        data = json.load(f)
    users = []
    for entry in data.get("relationships_following", []):
        if "string_list_data" in entry:
            users.append(entry["string_list_data"][0]["value"])
    return users

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        file = request.files["file"]
        with TemporaryDirectory() as tmpdir:
            zip_path = os.path.join(tmpdir, "data.zip")
            file.save(zip_path)

            with zipfile.ZipFile(zip_path, "r") as zip_ref:
                zip_ref.extractall(tmpdir)

            base_path = os.path.join(tmpdir, "connections", "followers_and_following")

            followers = extract_followers(os.path.join(base_path, "followers_1.json"))
            following = extract_following(os.path.join(base_path, "following.json"))

            # <-- Replace this part with the new code -->
            followers_set = set(followers)
            following_set = set(following)

            not_following_back = sorted(list(following_set - followers_set))
            not_following = sorted(list(followers_set - following_set))
            mutuals = sorted(list(followers_set & following_set))

            return render_template(
                "index.html",
                not_following_back=not_following_back,
                not_following=not_following,
                mutuals=mutuals,
                uploaded=True
            )

    return render_template("index.html", uploaded=False)


if __name__ == "__main__":
    app.run(debug=True)
