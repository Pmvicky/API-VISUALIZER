console.log("API Visualizer DevTools script loaded");

chrome.devtools.panels.create(
    "API Visualizer",
    "",
    "panel.html",
    function(panel) {
        console.log("API Visualizer panel created successfully");
    }
);