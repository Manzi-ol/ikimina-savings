"""Ikimina Savings - Group savings, contributions and small loans"""
from flask import Response, flash, redirect, request, session, url_for
import kit
from kit import create_app as _create_app, execute, get_row, insert, money, one, page, query, rows, update_row

SPEC = {'title': 'Ikimina Savings', 'subtitle': 'Group savings, contributions and small loans', 'tables': {'members': {'label': 'Members', 'display': 'name', 'columns': {'name': {'label': 'Member', 'type': 'text', 'required': True}, 'phone': {'label': 'Phone', 'type': 'text'}, 'joined': {'label': 'Joined', 'type': 'date'}}}, 'contributions': {'label': 'Contributions', 'columns': {'member_id': {'label': 'Member', 'type': 'relation', 'relation': 'members', 'display': 'name'}, 'amount': {'label': 'Amount', 'type': 'money', 'required': True}, 'date': {'label': 'Date', 'type': 'date'}}}, 'loans': {'label': 'Loans', 'columns': {'member_id': {'label': 'Member', 'type': 'relation', 'relation': 'members', 'display': 'name'}, 'amount': {'label': 'Amount', 'type': 'money', 'required': True}, 'repaid': {'label': 'Repaid', 'type': 'money'}, 'status': {'label': 'Status', 'type': 'select', 'options': ['pending', 'approved', 'repaid', 'rejected']}, 'created': {'label': 'Created', 'type': 'date'}}}, 'repayments': {'label': 'Repayments', 'columns': {'loan_id': {'label': 'Loan', 'type': 'relation', 'relation': 'loans', 'display': 'id'}, 'amount': {'label': 'Amount', 'type': 'money', 'required': True}, 'date': {'label': 'Date', 'type': 'date'}}}}, 'stats': [{'label': 'Total savings', 'sql': 'SELECT COALESCE(SUM(amount),0) FROM contributions', 'money': True}, {'label': 'Outstanding loans', 'sql': "SELECT COALESCE(SUM(amount-repaid),0) FROM loans WHERE status='approved'", 'money': True}, {'label': 'Members', 'sql': 'SELECT COUNT(*) FROM members'}], 'seed': {'members': [{'name': 'Aline Uwase', 'phone': '0788000021', 'joined': '2026-01-10'}, {'name': 'Eric Niyonzima', 'phone': '0788000022', 'joined': '2026-02-04'}, {'name': 'Claudine Mukamana', 'phone': '0788000023', 'joined': '2026-03-15'}], 'contributions': [{'member_id': 1, 'amount': 50000, 'date': '2026-10-01'}, {'member_id': 1, 'amount': 30000, 'date': '2026-11-01'}, {'member_id': 2, 'amount': 40000, 'date': '2026-10-01'}, {'member_id': 3, 'amount': 25000, 'date': '2026-10-01'}], 'loans': [{'member_id': 2, 'amount': 30000, 'repaid': 10000, 'status': 'approved', 'created': '2026-09-20'}]}}

def create(db_path=None):
    app = _create_app(SPEC, db_path=db_path)
    def savings(member_id):
        return one("SELECT COALESCE(SUM(amount),0) AS s FROM contributions WHERE member_id = ?", (member_id,))["s"]


    @app.route("/members/<int:mid>")
    def member(mid):
        m = get_row("members", mid)
        if not m:
            return page("Not found", "<p>Member not found.</p>"), 404
        total = savings(mid)
        loans = query("SELECT * FROM loans WHERE member_id = ? ORDER BY id DESC", (mid,))
        body = "<div class='grid'><div class='card'><div class='n'>%s</div><div>Saved</div></div>" \
               "<div class='card'><div class='n'>%s</div><div>Loan limit (3x)</div></div></div>" % (
                   kit.money(total), kit.money(total * 3))
        body += "<div class='card'><h2>Contribute</h2><form method='post' action='/contribute'>" \
                "<input type='hidden' name='member_id' value='%d'><label>Amount</label>" \
                "<input name='amount' type='number' min='1' step='0.01'><button class='btn' type='submit'>Save</button></form></div>" % mid
        body += "<h2 style='margin-top:22px'>Loans</h2><table><thead><tr><th>Amount</th><th>Repaid</th><th>Status</th><th></th></tr></thead><tbody>"
        for loan in loans:
            action = ""
            if loan["status"] == "pending":
                action = "<form class='inline' method='post' action='/loans/%d/approve'><button class='btn'>Approve</button></form>" % loan["id"]
            if loan["status"] == "approved":
                action = "<form class='inline' method='post' action='/loans/%d/repay'><input name='amount' type='number' step='0.01' style='max-width:120px'><button class='btn'>Repay</button></form>" % loan["id"]
            body += "<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (
                kit.money(loan["amount"]), kit.money(loan["repaid"]), kit.esc(loan["status"]), action)
        body += "</tbody></table>"
        return page(m["name"], body, "Member ledger")


    @app.route("/contribute", methods=["POST"])
    def contribute():
        try:
            mid = int(request.form.get("member_id", "0"))
            amount = float(request.form.get("amount", "0"))
        except ValueError:
            mid, amount = 0, 0
        if not get_row("members", mid):
            flash("Unknown member.", "error")
        elif amount <= 0:
            flash("Amount must be positive.", "error")
        else:
            insert("contributions", {"member_id": mid, "amount": amount, "date": kit.today_iso()})
            flash("Contribution saved.", "success")
        return redirect("/members/%d" % mid if mid else "/members")


    @app.route("/loans/request", methods=["POST"])
    def loan_request():
        try:
            mid = int(request.form.get("member_id", "0"))
            amount = float(request.form.get("amount", "0"))
        except ValueError:
            mid, amount = 0, 0
        limit = savings(mid) * 3
        if not get_row("members", mid):
            flash("Unknown member.", "error")
        elif amount <= 0 or amount > limit:
            flash("Loan must be positive and at most %s." % kit.money(limit), "error")
        else:
            insert("loans", {"member_id": mid, "amount": amount, "repaid": 0,
                             "status": "pending", "created": kit.today_iso()})
            flash("Loan request submitted.", "success")
        return redirect("/members/%d" % mid if mid else "/members")


    @app.route("/loans/<int:lid>/approve", methods=["POST"])
    def approve(lid):
        loan = get_row("loans", lid)
        if not loan:
            return page("Not found", "<p>Loan not found.</p>"), 404
        if loan["status"] != "pending":
            flash("Only pending loans can be approved.", "error")
        else:
            execute("UPDATE loans SET status='approved' WHERE id=?", (lid,))
            flash("Loan approved.", "success")
        return redirect("/members/%d" % loan["member_id"])


    @app.route("/loans/<int:lid>/repay", methods=["POST"])
    def repay(lid):
        loan = get_row("loans", lid)
        if not loan:
            return page("Not found", "<p>Loan not found.</p>"), 404
        try:
            amount = float(request.form.get("amount", "0"))
        except ValueError:
            amount = 0
        if loan["status"] != "approved":
            flash("Only approved loans can be repaid.", "error")
        elif amount <= 0 or amount > loan["amount"] - loan["repaid"]:
            flash("Repayment must be positive and within the outstanding balance.", "error")
        else:
            insert("repayments", {"loan_id": lid, "amount": amount, "date": kit.today_iso()})
            repaid = loan["repaid"] + amount
            status = "repaid" if repaid >= loan["amount"] else "approved"
            execute("UPDATE loans SET repaid=?, status=? WHERE id=?", (repaid, status, lid))
            flash("Repayment recorded.", "success")
        return redirect("/members/%d" % loan["member_id"])
    return app

app = create()

if __name__ == "__main__":
    app.run(debug=True)
