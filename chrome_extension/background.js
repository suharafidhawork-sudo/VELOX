// Background Service Worker
// Handles installation and state management

chrome.runtime.onInstalled.addListener(() => {
    console.log("VELOX Extension Installed");
    chrome.storage.local.set({ isMonitoring: false, classId: null });
});

// Listen for messages from popup or content script
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.action === "START_MONITORING") {
        console.log("Starting monitoring for class", request.classId);
        chrome.tabs.query({ active: true, currentWindow: true }, function (tabs) {
            const tab = tabs[0];
            if (!tab || !tab.url) {
                sendResponse({ status: "error", message: "No active tab found." });
                return;
            }

            const isSupportedMeeting = tab.url.startsWith("https://meet.google.com/") || tab.url.startsWith("https://zoom.us/");
            if (!isSupportedMeeting) {
                sendResponse({ status: "error", message: "Open Google Meet or Zoom to start monitoring." });
                return;
            }

            chrome.storage.local.set({
                isMonitoring: true,
                classId: request.classId
            });

            if (tab.id) {
                chrome.tabs.sendMessage(tabs[0].id, {
                    action: "INIT_MONITOR",
                    classId: request.classId
                }, (response) => {
                    if (chrome.runtime.lastError) {
                        console.log("Content script not ready:", chrome.runtime.lastError);
                        chrome.storage.local.set({ isMonitoring: false });
                        sendResponse({ status: "error", message: "Meeting page not ready. Refresh the meeting tab and try again." });
                        return;
                    }

                    sendResponse({ status: "started" });
                });
                return;
            }

            sendResponse({ status: "error", message: "Unable to access active tab." });
        });

        return true; // Keep channel open for async response
    }

    if (request.action === "STOP_MONITORING") {
        chrome.storage.local.set({ isMonitoring: false });
        chrome.tabs.query({ active: true, currentWindow: true }, function (tabs) {
            if (tabs[0]) {
                chrome.tabs.sendMessage(tabs[0].id, { action: "STOP_MONITOR" }, (response) => {
                    if (chrome.runtime.lastError) {
                        console.log("Content script not ready:", chrome.runtime.lastError);
                    }
                });
            }
            sendResponse({ status: "stopped" });
        });

        return true; // Keep channel open for async response
    }
});
