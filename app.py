import os,secrets,sqlite3
from contextlib import closing
from pathlib import Path
from flask import Flask,abort,jsonify,redirect,render_template,request,session,url_for
from content import CROPS,KEYWORDS,LANGS,NOTE,TOPICS,UI
from db import connect,init_db

def match(text,options):
    for code,names in options.items():
        if any(word.lower() in text for word in [code,*names,*KEYWORDS[code]]):
            return code

def create_app(database=None):
    app=Flask(__name__)
    path=str(database or Path(__file__).with_name("crop.db"))
    app.secret_key=os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    init_db(path)

    def lang():
        return session.get("lang","en")

    def index():
        return list(LANGS).index(lang())

    def query(sql,args=()):
        with closing(connect(path)) as con,con:
            cur=con.execute(sql,args)
            return cur.fetchall(),cur.lastrowid

    def page(name,status=200,**data):
        return render_template("page.html",page=name,**data),status

    @app.context_processor
    def shared():
        i=index()
        return {"t":{k:v[lang()] for k,v in UI.items()},"lang":lang(),"voice":LANGS[lang()],"crop_names":{k:v[i] for k,v in CROPS.items()},"topic_names":{k:v[i] for k,v in TOPICS.items()}}

    @app.get("/")
    def home():
        return page("home")

    @app.get("/chat")
    def chat():
        return page("chat")

    @app.get("/about")
    def about():
        return page("about")

    @app.get("/crops")
    def crops():
        rows,_=query("SELECT * FROM advisories ORDER BY id")
        return page("crops",rows=rows)

    @app.get("/history")
    def history():
        rows,_=query("SELECT a.*,h.created FROM consultation_history h JOIN advisories a ON a.id=h.advisory_id WHERE h.visitor=? ORDER BY h.id DESC LIMIT 50",(session.get("visitor",""),))
        return page("history",rows=rows)

    @app.get("/lang/<code>")
    def language(code):
        if code not in LANGS:
            abort(404)
        session["lang"]=code
        target=request.args.get("next","/")
        return redirect(target if target in {"/","/chat","/crops","/history","/about"} else url_for("home"))

    @app.post("/api/chat")
    def api_chat():
        data=request.get_json(silent=True)
        if not isinstance(data,dict):
            return jsonify(error="Invalid request"),400
        message=str(data.get("message",""))[:300].lower()
        crop=match(message,CROPS) or data.get("crop")
        topic=match(message,TOPICS)
        i=index()
        if not isinstance(crop,str) or crop not in CROPS:
            return jsonify(reply=UI["pick_crop"][lang()],crop=None,options=[v[i] for v in CROPS.values()])
        if not topic:
            return jsonify(reply=UI["pick_topic"][lang()],crop=crop,options=[v[i] for v in TOPICS.values()])
        rows,_=query("SELECT * FROM advisories WHERE crop=? AND topic=?",(crop,topic))
        session.setdefault("visitor",secrets.token_hex(16))
        _,record=query("INSERT INTO consultation_history(visitor,advisory_id) VALUES(?,?)",(session["visitor"],rows[0]["id"]))
        return jsonify(reply=f"{rows[0][lang()]} {NOTE[i]}",crop=crop,options=[v[i] for v in TOPICS.values()],consultation=record)

    @app.post("/api/feedback")
    def feedback():
        data=request.get_json(silent=True)
        if not isinstance(data,dict) or type(data.get("consultation")) is not int or type(data.get("helpful")) is not bool:
            return jsonify(error="Invalid request"),400
        owned,_=query("SELECT 1 FROM consultation_history WHERE id=? AND visitor=?",(data["consultation"],session.get("visitor","")))
        if not owned:
            return jsonify(error="Not found"),404
        query("INSERT OR REPLACE INTO feedback VALUES(?,?)",(data["consultation"],int(data["helpful"])))
        return jsonify(ok=True)

    @app.errorhandler(404)
    def missing(error):
        return page("missing",404)

    @app.errorhandler(sqlite3.Error)
    def failed(error):
        return jsonify(error="Database error"),500

    return app

if __name__=="__main__":
    create_app().run()
