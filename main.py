import os,base64
import httpx
from dotenv import load_dotenv
from fastapi import FastAPI,UploadFile,File,Form,HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
load_dotenv()
app=FastAPI(title="AgroSmart AI")
app.mount("/static",StaticFiles(directory="static"),name="static")
KEY=os.getenv("GEMINI_API_KEY","")
MODEL=os.getenv("GEMINI_MODEL","gemini-2.0-flash")
class Chat(BaseModel):
 message:str
 language:str="English"
 location:str=""
class Crop(BaseModel):
 location:str
 nitrogen:float|None=None
 phosphorus:float|None=None
 potassium:float|None=None
 ph:float|None=None
 soil_type:str="Unknown"
async def ai(parts):
 if not KEY:return None
 url=f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={KEY}"
 async with httpx.AsyncClient(timeout=60) as c:
  r=await c.post(url,json={"contents":[{"parts":parts}]})
  if r.status_code>=400:raise HTTPException(502,"Gemini API error. Check your API key/model.")
  try:return r.json()["candidates"][0]["content"]["parts"][0]["text"]
  except:return "AI returned no readable answer."
@app.get("/")
async def home():return FileResponse("static/index.html")
@app.get("/api/weather")
async def weather(location:str):
 async with httpx.AsyncClient(timeout=20) as c:
  g=await c.get("https://geocoding-api.open-meteo.com/v1/search",params={"name":location,"count":1})
  hits=g.json().get("results",[])
  if not hits:raise HTTPException(404,"Location not found.")
  p=hits[0]
  w=await c.get("https://api.open-meteo.com/v1/forecast",params={"latitude":p["latitude"],"longitude":p["longitude"],"current":"temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m","daily":"temperature_2m_max,temperature_2m_min,precipitation_probability_max","timezone":"auto","forecast_days":3})
  d=w.json()
 return {"place":", ".join(x for x in [p["name"],p.get("admin1"),p.get("country")] if x),"current":d.get("current",{}),"daily":d.get("daily",{}),"source":"Open-Meteo"}
@app.post("/api/crops")
async def crops(q:Crop):
 choices=[("Rice",(5.5,7.0),["Clay","Loamy"],"High","Needs dependable water and suitable lowland conditions."),("Maize",(5.5,7.5),["Loamy","Sandy loam"],"Medium","Well-drained soil is preferred."),("Groundnut",(5.8,7.0),["Sandy","Sandy loam","Loamy"],"Low–Medium","Needs well-drained soil."),("Millet",(5.5,8.0),["Sandy","Loamy","Sandy loam"],"Low","Some varieties tolerate relatively dry conditions."),("Cotton",(5.8,8.0),["Black","Loamy"],"Medium","Select a locally suitable variety."),("Banana",(6,7.5),["Loamy","Clay"],"High","Needs regular water and a longer growing period.")]
 out=[]
 for name,ph,soil,water,note in choices:
  score=55
  if q.ph is not None:score+=20 if ph[0]<=q.ph<=ph[1] else -12
  if q.soil_type!="Unknown":score+=15 if q.soil_type in soil else -5
  out.append({"name":name,"score":max(20,min(95,score)),"soil":soil,"water":water,"note":note})
 out.sort(key=lambda x:x["score"],reverse=True)
 return {"recommendations":out[:5],"method":"Starter rule-based suitability estimate, not a validated regional ML model.","notice":"Confirm with a soil test and local agricultural extension staff."}
@app.post("/api/chat")
async def chat(q:Chat):
 p=f"You are a cautious agriculture assistant. Answer in {q.language}. Location: {q.location or 'not given'}. Do not invent live data or prescribe chemical doses. Explain uncertainty and recommend local expert confirmation for important decisions. Question: {q.message}"
 ans=await ai([{"text":p}])
 return {"answer":ans or "AI is not connected. Add your Gemini API key in the .env file and restart the server."}
@app.post("/api/leaf")
async def leaf(image:UploadFile=File(...),language:str=Form("English")):
 if not image.content_type or not image.content_type.startswith("image/"):raise HTTPException(400,"Upload an image.")
 raw=await image.read()
 if len(raw)>8*1024*1024:raise HTTPException(400,"Image must be under 8 MB.")
 if not KEY:raise HTTPException(503,"Add GEMINI_API_KEY to .env to enable image AI.")
 prompt=f"Analyze this plant image in {language}. Identify likely crop only if visible; describe visible symptoms; list possible causes, not a definitive diagnosis; suggest safe next steps and local extension confirmation. Do not prescribe pesticide doses. Say if image is unclear."
 ans=await ai([{"text":prompt},{"inline_data":{"mime_type":image.content_type,"data":base64.b64encode(raw).decode()}}])
 return {"answer":ans}
