from flask import Flask, request, jsonify
import psycopg2, os
app = Flask(__name__)
def get_db():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "db"),
        database=os.getenv("DB_NAME", "barangdb"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", "pass123")
    )
def init_db():
    conn = get_db(); cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS barang (
            id SERIAL PRIMARY KEY,
            nama VARCHAR(100) NOT NULL,
            harga INT NOT NULL,
            kategori VARCHAR(50) DEFAULT 'umum'
        );
    """)
    cur.execute("SELECT COUNT(*) FROM barang;")
    if cur.fetchone()[0] == 0:
        seed = [
            ("Nike Air Max 270", 1450000, "sepatu"),
            ("Adidas Ultraboost 22", 1850000, "sepatu"),
            ("Vans Old Skool", 950000, "sepatu"),
            ("Converse Chuck Taylor", 750000, "sepatu"),
            ("Sandal Havaianas Brasil", 320000, "sandal"),
            ("Sandal Crocs Classic", 580000, "sandal"),
            ("Sandal Eiger Outdoor", 275000, "sandal"),
            ("Sandal Homyped Comfort", 195000, "sandal"),
        ]
        cur.executemany("INSERT INTO barang (nama, harga, kategori) VALUES (%s, %s, %s);", seed)
    conn.commit(); cur.close(); conn.close()
@app.route('/barang', methods=['GET'])
def list_barang():
    conn = get_db(); cur = conn.cursor()
    cur.execute("SELECT id, nama, harga, kategori FROM barang ORDER BY kategori, nama;")
    rows = cur.fetchall(); cur.close(); conn.close()
    return jsonify([{"id":r[0],"nama":r[1],"harga":r[2],"kategori":r[3]} for r in rows])
@app.route('/barang', methods=['POST'])
def add_barang():
    data = request.get_json()
    conn = get_db(); cur = conn.cursor()
    cur.execute(
        "INSERT INTO barang (nama, harga, kategori) VALUES (%s,%s,%s) RETURNING id;",
        (data['nama'], data['harga'], data.get('kategori','umum'))
    )
    id_baru = cur.fetchone()[0]
    conn.commit(); cur.close(); conn.close()
    return jsonify({"id":id_baru,"nama":data['nama'],"harga":data['harga']}), 201
@app.route('/barang/<int:id>', methods=['DELETE'])
def delete_barang(id):
    conn = get_db(); cur = conn.cursor()
    cur.execute("DELETE FROM barang WHERE id = %s;", (id,))
    conn.commit(); cur.close(); conn.close()
    return jsonify({"deleted": id}), 200
if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=8080)
