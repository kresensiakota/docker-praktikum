from flask import Flask, render_template, request, redirect, url_for
import requests, os
app = Flask(__name__)
API_URL = os.getenv("API_URL", "http://api:8080")
@app.route("/")
def index():
    try:
        data = requests.get(f"{API_URL}/barang", timeout=5).json()
    except:
        data = []
    sepatu = [b for b in data if b.get("kategori") == "sepatu"]
    sandal = [b for b in data if b.get("kategori") == "sandal"]
    return render_template("index.html", sepatu=sepatu, sandal=sandal)
@app.route("/tambah", methods=["POST"])
def tambah():
    requests.post(f"{API_URL}/barang", json={
        "nama": request.form.get("nama"),
        "harga": int(request.form.get("harga", 0)),
        "kategori": request.form.get("kategori", "umum")
    }, timeout=5)
    return redirect(url_for("index"))
@app.route("/hapus/<int:id>", methods=["POST"])
def hapus(id):
    requests.delete(f"{API_URL}/barang/{id}", timeout=5)
    return redirect(url_for("index"))
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
