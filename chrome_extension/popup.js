document.addEventListener('DOMContentLoaded', () => {
    const startBtn = document.getElementById('startBtn');
    const stopBtn = document.getElementById('stopBtn');
    const testBtn = document.getElementById('testBtn');
    const classInput = document.getElementById('classId');
    const statusDiv = document.getElementById('status');
    const connectionStatus = document.getElementById('connectionStatus');
    const inputsDiv = document.getElementById('inputs');

    // Test Backend Connection
    testBtn.addEventListener('click', async () => {
        testBtn.disabled = true;
        testBtn.innerText = "Testing...";
        connectionStatus.innerText = "Testing connection...";
        connectionStatus.className = "connection-status";

        try {
            const response = await fetch('http://10.215.23.30:8000/health', {
                method: 'GET',
                mode: 'cors'
            });
            
            if (response.ok) {
                const data = await response.json();
                connectionStatus.innerText = `OK Backend Connected (${data.status})`;
                connectionStatus.className = "connection-status connected";
            } else {
                connectionStatus.innerText = `ERROR Backend Error: ${response.status}`;
                connectionStatus.className = "connection-status disconnected";
            }
        } catch (error) {
            connectionStatus.innerText = `ERROR Backend Unreachable: ${error.message}`;
            connectionStatus.className = "connection-status disconnected";
            console.error("Backend test failed:", error);
        }

        testBtn.disabled = false;
        testBtn.innerText = "Test Backend Connection";
    });

    // Load State
    chrome.storage.local.get(['isMonitoring', 'classId'], (result) => {
        if (result.isMonitoring) {
            showRunningState();
            if (result.classId) classInput.value = result.classId;
        }
    });

    startBtn.addEventListener('click', () => {
        const cId = classInput.value;

        if (!cId) {
            statusDiv.innerText = "Please enter Class ID";
            statusDiv.style.color = "#f87171";
            return;
        }

        chrome.runtime.sendMessage({
            action: "START_MONITORING",
            classId: cId
        }, (response) => {
            if (chrome.runtime.lastError) {
                statusDiv.innerText = "Error: " + chrome.runtime.lastError.message;
                statusDiv.style.color = "#f87171";
                console.error("Message failed:", chrome.runtime.lastError);
            } else if (response && response.status === "started") {
                showRunningState();
            } else if (response && response.message) {
                statusDiv.innerText = response.message;
                statusDiv.style.color = "#f87171";
            }
        });
    });

    stopBtn.addEventListener('click', () => {
        chrome.runtime.sendMessage({ action: "STOP_MONITORING" }, (response) => {
            if (chrome.runtime.lastError) {
                statusDiv.innerText = "Error: " + chrome.runtime.lastError.message;
                statusDiv.style.color = "#f87171";
                console.error("Message failed:", chrome.runtime.lastError);
            } else if (response) {
                showStoppedState();
            }
        });
    });

    function showRunningState() {
        startBtn.style.display = 'none';
        inputsDiv.style.display = 'none';
        stopBtn.style.display = 'block';
        statusDiv.innerText = "Monitoring Active";
        statusDiv.style.color = "#34d399";
    }

    function showStoppedState() {
        startBtn.style.display = 'block';
        inputsDiv.style.display = 'block';
        stopBtn.style.display = 'none';
        statusDiv.innerText = "Monitoring Stopped";
        statusDiv.style.color = "#94a3b8";
    }
});
