let cpuData=[]
let ramData=[]
let diskData=[]
let labels=[]
let riskData=[]


// -------- CREATE CHARTS --------

function chartOptions(label,dataArray){
    return {
        type:"line",
        data:{
            labels:labels,
            datasets:[{
                label:label,
                data:dataArray,
                tension:0.4,
                borderWidth:3,
                pointRadius:2
            }]
        },
        options:{
            responsive:true,
            animation:false,
            scales:{
                x:{
                    ticks:{
                        maxTicksLimit:6,
                        maxRotation:0,
                        minRotation:0,
                        color:"white"
                    },
                    grid:{color:"#334155"}
                },
                y:{
                    beginAtZero:true,
                    ticks:{color:"white"},
                    grid:{color:"#334155"}
                }
            },
            plugins:{
                legend:{
                    labels:{color:"white"}
                }
            }
        }
    }
}

const cpuChart = new Chart(document.getElementById("cpuChart"), chartOptions("CPU %",cpuData))
const ramChart = new Chart(document.getElementById("ramChart"), chartOptions("RAM %",ramData))
const diskChart = new Chart(document.getElementById("diskChart"), chartOptions("Disk %",diskData))
const riskChart = new Chart(document.getElementById("riskChart"), chartOptions("Failure Risk %",riskData))


// ---------- FETCH DATA ----------
async function fetchData(){

    let res=await fetch("/status")
    let data=await res.json()

    let cpu=data.metrics.cpu
    let ram=data.metrics.ram
    let disk=data.metrics.disk
    let risk=data.risk || 0

    let time=new Date().toLocaleTimeString()

    // values
    document.getElementById("cpu").innerText=cpu+"%"
    document.getElementById("ram").innerText=ram+"%"
    document.getElementById("disk").innerText=disk+"%"
    document.getElementById("time").innerText=data.metrics.time

    // status
    let status=data.status.toLowerCase()
    document.getElementById("status").innerText=status.toUpperCase()

    let card=document.getElementById("statusCard")
    card.classList.remove("normal","warning","critical")
    card.classList.add(status)

    // reason
    document.getElementById("reason").innerText=data.reason

    // confidence
    document.getElementById("confidence").innerText=
    Math.round(data.confidence*100)+"%"

    // recovery action
    document.getElementById("autoRecovery").innerText=
    data.recovery_action

    // dataset recovery counts
    document.getElementById("recoveryCount").innerText =
    data.restored_rows || 0

    document.getElementById("missingCount").innerText =
    data.missing_rows || 0

    // location
    if(data.location && data.location.city){
        document.getElementById("location").innerText=
        data.location.city+", "+data.location.country
    }

    // -------- GRAPH DATA --------
    labels.push(time)
    cpuData.push(cpu)
    ramData.push(ram)
    diskData.push(disk)
    riskData.push(risk)

    if(labels.length>10){
        labels.shift()
        cpuData.shift()
        ramData.shift()
        diskData.shift()
        riskData.shift()
    }

    cpuChart.update()
    ramChart.update()
    diskChart.update()
    riskChart.update()
}


// -------- MANUAL RECOVERY BUTTON --------
async function runRecovery(){
    let res=await fetch("/recover")
    let data=await res.json()

    document.getElementById("autoRecovery").innerText=
    data.recovery_action
}


// -------- LOAD LOGS --------
async function loadLogs(){
    let res=await fetch("/logs")
    let logs=await res.json()

    let list=document.getElementById("logList")
    list.innerHTML=""

    logs.slice().reverse().forEach(log=>{
        let li=document.createElement("li")
        li.innerText=`${log.time} | ${log.level} | ${log.action}`
        list.appendChild(li)
    })
}


// -------- AUTO RUN --------
setInterval(fetchData,2000)
fetchData()
loadLogs()
