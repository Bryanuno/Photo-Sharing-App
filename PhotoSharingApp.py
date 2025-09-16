from flask import Flask, render_template_string, request, redirect, url_for, send_from_directory
import os, uuid

app = Flask(__name__)
UPLOAD_FOLDER = "photos"
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

HTML = """
<!DOCTYPE html>
<html>
<head>
<title>Photo Sharing App</title>
<style>
body { font-family: Arial; margin: 40px; }
.gallery { display: flex; flex-wrap: wrap; gap: 16px;}
.img-box { border:1px solid #ccc; padding:8px; border-radius:8px; }
img { max-width:200px; max-height:180px; border-radius:8px;}
</style>
</head>
<body>
<h1>Photo Sharing App</h1>
<form method="post" enctype="multipart/form-data">
    <input type="file" name="photo" accept="image/*" required>
    <input type="text" name="caption" placeholder="Caption" style="width:200px;">
    <button>Upload</button>
</form>
<hr/>
<div class="gallery">
{% for p in photos %}
  <div class="img-box">
    <img src="{{url_for('photo', fn=p[0])}}" /><br>
    <small>{{p[1]}}</small>
  </div>
{% endfor %}
</div>
</body>
</html>
"""

def get_photos():
    photos = []
    for fn in sorted(os.listdir(UPLOAD_FOLDER)):
        if fn.endswith(".jpg") or fn.endswith(".png"):
            capfile = os.path.join(UPLOAD_FOLDER, fn + ".txt")
            caption = ""
            if os.path.exists(capfile):
                with open(capfile) as f:
                    caption = f.read().strip()
            photos.append((fn, caption))
    return photos[::-1]

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        file = request.files["photo"]
        ext = os.path.splitext(file.filename)[-1]
        fn = f"{uuid.uuid4().hex}{ext}"
        file.save(os.path.join(UPLOAD_FOLDER, fn))
        caption = request.form.get("caption", "")
        with open(os.path.join(UPLOAD_FOLDER, fn + ".txt"), "w") as f:
            f.write(caption)
    return render_template_string(HTML, photos=get_photos())

@app.route("/photos/<fn>")
def photo(fn):
    return send_from_directory(UPLOAD_FOLDER, fn)

if __name__ == "__main__":
    app.run(debug=True)