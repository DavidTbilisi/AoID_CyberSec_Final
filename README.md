## 🎯 **პროექტის მიზანი**

ამ პროექტში შენ არ წერ ახალ ფუნქციონალს.
შენი მიზანია **უკვე არსებული Flask აპის უსაფრთხოების გამყარება** და ყველა კრიტიკული სისუსტის აღმოფხვრა.

აპში განზრახ ჩადებულია დაუცველობები (SQL Injection, სუსტი ავთენტიფიკაცია, როლების ცუდი შემოწმება, ლოგინგის ნაკლებობა და სხვა).

შენი ამოცანაა — **ყველა უსაფრთხოების ხარვეზის გამოსწორება.**

---

## ⚙️ დაყენება (Setup)

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate
```

- დააინსტალირეთ საჭირო პაკეტები:

```bash
python -m pip install -r requirements.txt
```

- დააინიციალიზირე გარემო (DB + security.log) და საწყისი მომხმარებლები:

```bash
python scripts/setup_env.py        # init + seed (idempotent)
python scripts/setup_env.py --init # მხოლოდ init
python scripts/setup_env.py --seed # მხოლოდ seed
```

- აპის გაშვება (დეველოპმენტისთვის):

```bash
python app.py
# ან გამოიყენე flask თუ გსურს: FLASK_APP=app.py flask run
```

გაითვალისწინე: `app.db` და `security.log` შეიქმნება ავტომატურად `scripts/setup_env.py` გამოყენებით.


## 📂 **რა ფაილებს იღებ**

* `app.py` — მთავარი Flask აპი (უკვე დაწერილი სტრუქტურა)
* `security.log` — შეიქმნება ავტომატურად
* `app.db` — SQLite ბაზა (შენ არ ცვლი სტრუქტურას)

---

# ✅ **დავალებები**

## **1️⃣ პაროლების უსაფრთხო hashing**

ამჟამად პაროლები ინახება *უბრალო ტექსტით*.

შენ უნდა:

* გამოიყენო **bcrypt** ან **argon2**
* სწორად შეასრულო hashing
* სწორად შეასრულო პაროლის შემოწმება

🔧 შესაცვლელი ფუნქციები:

```python
hash_password()
verify_password()
```

---

## **2️⃣ SQL Injection-ის აღმოფხვრა**

`/login` როუტში მოძებნე **განზრახ დაუცველი SQL კოდი**.

შენ უნდა:

* ამოიღო string concatenation
* გამოიყენო **parameterized queries**

---

## **3️⃣ შეყვანის ვალიდაცია (Input Validation)**

`username` და `password` პარამეტრები არ მოწმდება.

შენ უნდა:

* განახორციელო მინიმუმ:
  * სიგრძის შემოწმება
  * აკრძალული სიმბოლოების გაფილტვრა
* სურვილის შემთხვევაში შეგიძლია RegEx გამოიყენო.

---

## **4️⃣ როლებზე დაფუძნებული წვდომის კონტროლი (RBAC)**

`@role_required("admin")` დეკორატორი *არ ამოწმებს* მომხმარებლის როლს.

შენ უნდა:

* სწორად შეამოწმო session-ში არსებული მომხმარებლის როლი
* არადამთხვევის შემთხვევაში გამოიყენო `abort(403)`

---

## **5️⃣ უსაფრთხოების ლოგირება (Security Logging)**

აპლიკაციაში უნდა ჩაიწეროს:

* წარუმატებელი ავტორიზაციები
* საეჭვო ქცევა
* IP ცვლილებები

შენ უნდა:

* სწორ ადგილებში გამოიძახო `log_security_event()`
* ლოგებში ჩაწერო:

  * მოვლენის ტიპი
  * მომხმარებელი
  * დეტალები

---

## **6️⃣ "Impossible Travel" / საეჭვო ლოკაციის ამოცნობა**

თუ მომხმარებელი ერთ ლოგინს აკეთებს თბილისიდან, შემდეგ 10 წამში — გერმანიიდან, ეს საეჭვოა.

შენ უნდა:

* შეადარო `last_login_ip` და ახლანდელი IP
* თუ დიდი ცვლილებაა, ჩაწერო event:
  `"impossible_travel"`
* განაახლო:

  * `last_login_ip`
  * `last_login_at`

(გეოლოკაციის API-ს გამოყენება *სავალდებულო არაა*, შეგიძლია უბრალოდ IP-ს შედარება.)

---

## **7️⃣ წარუმატებელი ავტორიზაციების კონტროლი**

შენ უნდა:

* ლოგინგი გააკეთო ყოველი წარუმატებელი ლოგინისას
* სურვილის შემთხვევაში დამატება:
  * brute-force protection (მაგ. 5 მცდელობაზე დროებითი ბლოკი)

---

## **8️⃣ მოკლე STRIDE საფრთხის მოდელის დამზადება**

ცალკე `.md` ფაილში დაწერე:

* S – Spoofing: რა საფრთხეებია?
* T – Tampering: რა შეიძლება შეცვალოს თავდამსხმელმა?
* R – Repudiation: სად გჭირდება აუდიტი?
* I – Information Disclosure: რა შეიძლება გაიტანოს?
* D – Denial of Service: რა ნაწილები შეიძლება გადაიტვირთოს?
* E – Elevation of Privilege: როგორ შეიძლება როლების გვერდის ავლა?

ეს უნდა იყოს **პრაქტიკული**, არა თეორიული.

---

# 📌 **სავალდებულო მოთხოვნები**

* არ ცვლი აპის არქიტექტურას
* არ ცვლი DB schema-ს
* არ ცვლი HTML ტემპლეიტებს
* არ ამატებ ახალ როუტებს (გარდა საჭიროების შემთხვევაში API logging endpoint-ის)

შენ მხოლოდ **უსაფრთხოებას** აძლიერებ.

---

# 🚀 **რას შეფასდება?**

| კრიტერიუმი          | ქულები |
| ------------------- | ------ |
| პაროლების hashing   | 20     |
| SQLi გამოსწორება    | 20     |
| Input validation    | 10     |
| RBAC მუშაობს სწორად | 10     |
| ლოგინგი სრულყოფილი  | 15     |
| Impossible travel   | 10     |
| STRIDE მოდელი       | 15     |

---

# ❗ რჩევა

პროექტი არ არის "გუგლისთვის" ან "AI-სთვის".
შეფასდება:

* ლოგიკა
* აზროვნება
* საკვანძო საკონტროლო წერტილების დაცვა

თუ რომელიმე ნაწილი თუნდაც ძალიან კარგად არის გაკეთებული, მაგრამ ვერ ხსნი როგორ — ის არ ჩაითვლება.

---

# 📄 **უსაფრთხოების ანგარიშის შაბლონი**
შეადგინე უსაფრთხოების ანგარიში შემდეგი შაბლონის მიხედვით:
# SECURITY_REPORT.md
# Security Report for [Project Name]
Date: [Date]
## Executive Summary
[Brief summary of the security improvements made, key vulnerabilities addressed, and overall impact on application security.]
## Changes Made
- [Brief description of changes made in each function]
## Vulnerabilities Addressed
1. **Password Storage**:
   - [Description of the issue and how it was fixed]
2. **SQL Injection**:
    - [Description of the issue and how it was fixed]
3. **Input Validation**:
    - [Description of the issue and how it was fixed]
4. **Role-Based Access Control (RBAC)**:
    - [Description of the issue and how it was fixed]
5. **Security Logging**:
    - [Description of the issue and how it was fixed]
6. **Impossible Travel Detection**:
    - [Description of the issue and how it was fixed]
7. **Failed Login Tracking**:
    - [Description of the issue and how it was fixed]
## Security Impact
[Discussion of the overall security impact of the changes made, including any remaining risks or recommendations for future improvements.]
## Verification Steps
[Instructions on how to verify the security improvements, including running tests or manual verification steps.]

