$(function(){
  $(".filters .chip").on("click",function(){
    const active=!$(this).hasClass("on")
    $(".filters .chip").removeClass("on")
    $(this).toggleClass("on",active)
    $(".item").show()
    if(active)$(".item").not(`[data-crop="${$(this).data("filter")}"]`).hide()
  })

  if(!$("#log").length)return

  const t=CONFIG.t
  const synth=window.speechSynthesis
  const Recognition=window.SpeechRecognition||window.webkitSpeechRecognition
  let crop=null,last="",consultation=null,busy=false,version=0

  function add(text,who="bot"){
    const item=$("<div>").addClass("msg "+who).text(text).appendTo("#log")
    $("#log").stop().animate({scrollTop:$("#log")[0].scrollHeight},250)
    return item
  }

  let warned=false

  function voicesReady(){
    return new Promise(resolve=>{
      if(!synth||pickVoice())return resolve()
      let timer
      const done=()=>{
        synth.removeEventListener("voiceschanged",changed)
        clearTimeout(timer)
        resolve()
      }
      const changed=()=>{if(pickVoice())done()}
      synth.addEventListener("voiceschanged",changed)
      timer=setTimeout(done,1500)
    })
  }

  function pickVoice(){
    const wanted=CONFIG.voice.toLowerCase()
    const voices=synth.getVoices()
    const normal=voice=>voice.lang.replace("_","-").toLowerCase()
    return voices.find(voice=>normal(voice)===wanted)||voices.find(voice=>normal(voice).split("-")[0]===wanted.split("-")[0])
  }

  async function speak(text){
    if(!synth||!text)return
    synth.cancel()
    await voicesReady()
    const voice=pickVoice()
    if(!voice&&!CONFIG.voice.startsWith("en")){
      if(!warned)add(t.novoice_tts)
      warned=true
    }
    const utterance=new SpeechSynthesisUtterance(text)
    utterance.lang=voice?voice.lang:CONFIG.voice
    if(voice)utterance.voice=voice
    setTimeout(()=>synth.speak(utterance),60)
  }

  function options(list){
    $("#options").empty().append(list.map(label=>$("<button>").addClass("chip").text(label).on("click",()=>send(label))))
  }

  function post(url,body){
    return $.ajax({url,method:"POST",contentType:"application/json",data:JSON.stringify(body)})
  }

  async function send(text){
    const message=text.trim()
    if(!message||busy)return
    const current=version
    busy=true
    add(message,"user")
    $("#input").val("")
    const typing=add("","bot typing")
    try{
      const data=await post("/api/chat",{message,crop})
      if(current!==version)return
      crop=data.crop
      last=data.reply
      consultation=data.consultation||null
      add(last)
      options(data.options)
      $(".rate").css("display",consultation?"flex":"none")
      speak(last)
    }catch{
      if(current===version)add(t.error)
    }finally{
      typing.remove()
      busy=false
    }
  }

  function restart(){
    synth?.cancel()
    version++
    busy=false
    crop=consultation=null
    last=t.pick_crop
    $("#log").empty()
    $(".rate").hide()
    add(last)
    options(Object.values(CONFIG.crops))
  }

  async function rate(helpful){
    if(!consultation)return
    try{
      await post("/api/feedback",{consultation,helpful})
      $(".rate").hide()
      add(t.thanks)
    }catch{add(t.error)}
  }

  $("#send").on("click",()=>send($("#input").val()))
  $("#input").on("keydown",event=>{if(event.key==="Enter"&&!event.originalEvent.isComposing)send($("#input").val())})
  $("#repeat").on("click",()=>speak(last))
  $("#stop").on("click",()=>synth?.cancel())
  $("#restart").on("click",restart)
  $("#helpful").on("click",()=>rate(true))
  $("#unhelpful").on("click",()=>rate(false))
  $("#mic").on("click",function(){
    if(!Recognition)return add(t.novoice)
    if($(this).hasClass("live"))return
    synth?.cancel()
    const recognition=new Recognition()
    recognition.lang=CONFIG.voice
    recognition.onresult=event=>send(event.results[0][0].transcript)
    recognition.onerror=()=>add(t.novoice)
    recognition.onend=()=>$(this).removeClass("live")
    $(this).addClass("live")
    recognition.start()
  })

  restart()
  const chosen=CONFIG.crops[new URLSearchParams(location.search).get("crop")]
  if(chosen)send(chosen)
})
