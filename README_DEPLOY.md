# SENKU Glory - Render deploy

## 1. Ye files Termux se copy karein (zip mein nahi hain)
Ye modules app chalane ke liye zaroori hain, lekin mere paas nahi the. Apne Termux folder se
repo ke root (app.py ke saath) mein copy karein:
- CGUFF_pb2.py, CGUTeam_pb2.py, thunderFF_pb2.py, StartMatch_pb2.py, infoClan_pb2.py, reqClan_pb2.py
- message_ids.py
- protobuf_decoder/ (folder, agar pip package nahi chalta)
- assets/ folder ki saari files (guild-emblem.png sahit)

## 2. GitHub par push karein
Is folder ko GitHub repo bana kar push karein.

## 3. Render par deploy
- New > Blueprint (render.yaml use hoga) YA New > Web Service
- Build: pip install -r requirements.txt
- Start: python app.py
- Environment: ADMIN_USERNAME aur ADMIN_PASSWORD set karein (defaults: senkucodex / SENKU90). Agar Render par purani ADMIN_PASSWORD set hai to usay zaroor update karein
- Persistent disk: DATA_DIR=/var/data (render.yaml mein disk set hai; disk ke liye paid plan chahiye)

## 4. Check
- https://<your-service>.onrender.com/ khulna chahiye
- Admin login: username = ADMIN_USERNAME (default senkucodex), password = ADMIN_PASSWORD (default SENKU90)

## Notes
- Render har port ko PORT env se deta hai; app wahi use karta hai.
- Bina persistent disk ke redeploy par users, squads aur coupons delete ho sakte hain.
