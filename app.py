from flask import Flask, render_template, request
import re

app = Flask(__name__)

# ---------------- Boarding logic ----------------
def generate_sequence(file_content):
    lines = file_content.strip().splitlines()
    bookings = []

    for line in lines[1:]:  # skip header
        if not line.strip():
            continue
        parts = re.split(r'[\t, ]+', line.strip())
        if len(parts) < 2:
            continue
        booking_id = parts[0]
        seat_labels = [s.strip().upper() for s in re.split(r'[,\s;]+', parts[1]) if s]
        bookings.append({"Booking_ID": booking_id, "Seats": seat_labels})

    group_a = []
    group_other = []

    for b in bookings:
        a_seats = [s for s in b["Seats"] if s.startswith("A")]
        if a_seats:
            max_a_num = max(int(re.search(r'\d+', s).group()) for s in a_seats)
            group_a.append((b["Booking_ID"], max_a_num))
        else:
            group_other.append(b["Booking_ID"])  # keep input order

    # Sort group A by max A seat descending
    group_a.sort(key=lambda x: -x[1])

    # Combine final sequence
    final_sequence = [b[0] for b in group_a] + group_other
    sequence = [{"Seq": i+1, "Booking_ID": b} for i, b in enumerate(final_sequence)]
    return sequence

# ---------------- Flask routes ----------------
@app.route('/')
def index():
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload_file():
    file = request.files['file']
    if not file:
        return "No file uploaded", 400
    content = file.read().decode('utf-8')
    result = generate_sequence(content)
    return render_template('result.html', result=result)


if __name__ == '__main__':
    app.run(debug=True)
