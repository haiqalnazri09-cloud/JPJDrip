import os
from fastapi import FastAPI, Form
from fastapi.middleware.cors import CORSMiddleware
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

app = FastAPI(title="JPJDrip API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def detect_state(plate: str) -> str:
    clean = plate.strip().upper()
    prefix_map = {
        "A": "Perak",
        "B": "Selangor",
        "C": "Pahang",
        "D": "Kelantan",
        "F": "Putrajaya",
        "J": "Johor",
        "K": "Kedah",
        "M": "Melaka",
        "N": "Negeri Sembilan",
        "P": "Penang",
        "Q": "Sarawak",
        "R": "Perlis",
        "S": "Sabah",
        "T": "Terengganu",
        "V": "Kuala Lumpur",
        "W": "Kuala Lumpur",
        "X": "Special Series",
        "Z": "Military / Armed Forces",
    }
    return prefix_map.get(clean[0], "Malaysia") if clean else "Malaysia"


@app.get("/")
def health():
    return {"status": "JPJDrip Backend Running"}


@app.get("/api/listings")
def get_listings(q: str = "", status: str = ""):
    query = supabase.table("listings").select("*").order("id", desc=True)
    if q:
        query = query.ilike("plate_number", f"%{q.strip()}%")
    if status:
        query = query.eq("status", status)
    res = query.execute()
    return {"listings": res.data or []}


@app.post("/api/listings")
def add_listing(
    plate_number: str = Form(...),
    category: str = Form("Standard"),
    price_myr: float = Form(...),
    seller_name: str = Form(...),
    contact_info: str = Form(...),
    notes: str = Form(""),
):
    clean_plate = plate_number.strip().upper()
    data = {
        "plate_number": clean_plate,
        "state_origin": detect_state(clean_plate),
        "category": category,
        "price_myr": price_myr,
        "seller_name": seller_name.strip(),
        "contact_info": contact_info.strip(),
        "notes": notes.strip(),
        "status": "Available",
    }
    supabase.table("listings").insert(data).execute()
    return {"message": "Added"}


@app.post("/api/listings/{item_id}/update")
def update_listing(item_id: int, price_myr: float = Form(...), status: str = Form(...)):
    supabase.table("listings").update({"price_myr": price_myr, "status": status}).eq("id", item_id).execute()
    return {"message": "Updated"}


@app.post("/api/listings/{item_id}/delete")
def delete_listing(item_id: int):
    supabase.table("listings").delete().eq("id", item_id).execute()
    return {"message": "Deleted"}
