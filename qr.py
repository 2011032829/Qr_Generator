from flask import Flask, request, render_template_string, send_file, jsonify
import qrcode
import io

app = Flask(__name__)

# HTML + CSS + JS in one file
html_code = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>QR Code Generator</title>
  <style>
    body { font-family: Arial, sans-serif; background: #f4f6f9;
           display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }
    .container { background: white; padding: 20px; border-radius: 12px;
                 box-shadow: 0 4px 10px rgba(0,0,0,0.1); text-align: center; width: 350px; }
    input, button { padding: 10px; margin: 8px 0; width: 100%; border: 1px solid #ccc;
                    border-radius: 6px; font-size: 14px; }
    button { background: #007bff; color: white; cursor: pointer; }
    button:hover { background: #0056b3; }
    img { margin-top: 15px; max-width: 100%; border: 2px solid #ddd; border-radius: 8px; }
  </style>
</head>
<body>
  <div class="container">
    <h2>QR Code Generator</h2>
    <input type="text" id="data" placeholder="Enter text or URL">
    <input type="text" id="filename" placeholder="Enter filename">
    <button onclick="generateQR()">Generate</button>
    <div id="result"></div>
  </div>

  <script>
    async function generateQR() {
      const data = document.getElementById("data").value.trim();
      const filename = document.getElementById("filename").value.trim() || "qrcode";

      if (!data) {
        alert("Please enter some text or a URL.");
        return;
      }

      const response = await fetch("/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ data, filename })
      });

      if (response.ok) {
        const blob = await response.blob();
        const url = URL.createObjectURL(blob);

        document.getElementById("result").innerHTML = `
          <h4>Your QR Code:</h4>
          <img src="${url}" alt="QR Code">
          <a href="${url}" download="${filename}.png">
            <button>Download QR Code</button>
          </a>
        `;
      } else {
        alert("Error generating QR Code.");
      }
    }
  </script>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(html_code)

@app.route("/generate", methods=["POST"])
def generate_qr():
    try:
        data = request.json.get("data", "")
        filename = request.json.get("filename", "qrcode")

        if not data:
            return jsonify({"error": "No data provided"}), 400

        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=10,
            border=4
        )
        qr.add_data(data)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")

        img_io = io.BytesIO()
        img.save(img_io, 'PNG')
        img_io.seek(0)

        # Flask 2.x
        try:
            return send_file(img_io, mimetype="image/png",
                             download_name=f"{filename}.png")
        # Flask 1.x fallback
        except TypeError:
            return send_file(img_io, mimetype="image/png",
                             attachment_filename=f"{filename}.png")

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)
