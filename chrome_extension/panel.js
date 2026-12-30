const captureToggle = document.getElementById("captureToggle");
const clearButton = document.getElementById("clearButton");
const apiList = document.getElementById("apiList");
const apiDetails = document.getElementById("apiDetails");
const explainButton = document.getElementById("explainButton");
const aiResults = document.getElementById("aiResults");

// Store captured API calls
let capturedApis = [];
let selectedApi=null;
// Hide sensitive request and response headers
function cleanHeaders(headers) {
    const sensitiveHeaders = [
        "authorization",
        "cookie",
        "set-cookie"
    ];

    return headers
        .filter(header =>
            !sensitiveHeaders.includes(header.name.toLowerCase())
        )
        .map(header => ({
            name: header.name,
            value: header.value
        }));
}
// Display details of the selected API
function displayApiDetails(api) {
    apiDetails.innerHTML = "";

    function addDetail(title, value) {
        const heading = document.createElement("h4");
        heading.textContent = title;

        const content = document.createElement("pre");
        content.textContent = value ?? "Not available";

        apiDetails.append(heading, content);
    }

    addDetail("Method", api.method);
    addDetail("URL", api.url);
    addDetail("Status", String(api.status));

    addDetail(
        "Request Headers",
        JSON.stringify(api.requestHeaders, null, 2)
    );

    addDetail(
        "Request Body",
        api.requestBody || "No request body"
    );

    addDetail(
        "Response Headers",
        JSON.stringify(api.responseHeaders, null, 2)
    );

    addDetail(
        "Response Body",
        api.responseBody || "No response body available"
    );
}
// Display captured API calls
function displayApis() {
    apiList.innerHTML = "";

    if (capturedApis.length === 0) {
        apiList.textContent = "No API calls captured yet.";
        return;
    }

    capturedApis.forEach(api => {
        const card = document.createElement("div");
        card.className = "api-card";

        const method = document.createElement("strong");
        method.textContent = api.method + " ";

        const url = document.createElement("span");
        url.textContent = api.url;

        const status = document.createElement("p");
        status.className = "status";
        status.textContent = "Status: " + api.status;

        card.append(method, url, status);

// Open API details when the card is clicked
        card.addEventListener("click", function () {
        selectedApi=api;
        explainButton.disabled = false;
        aiResults.innerHTML="";

        displayApiDetails(api)
        });

apiList.appendChild(card);
    });
}

// Listen for completed browser requests
chrome.devtools.network.onRequestFinished.addListener(
    function (request) {

        // Capture only Fetch and XHR requests
        if (
            request._resourceType !== "xhr" &&
            request._resourceType !== "fetch"
        ) {
            return;
        }

        // Don't capture when the switch is OFF
        if (!captureToggle.checked) {
            return;
        }

        const apiData = {
            method: request.request.method,
            url: request.request.url,
            status: request.response.status,
            mimeType: request.response.content.mimeType,
            requestHeaders: cleanHeaders(
                request.request.headers
            ),
            responseHeaders: cleanHeaders(
                request.response.headers
            ),
            requestBody: request.request.postData
                ? request.request.postData.text
                : null,
            responseBody: null
        };

        // Retrieve response body
        request.getContent(function (content, encoding) {

            apiData.responseBody = content;

            apiData.responseEncoding = encoding;

            const apiPayload={
                method : apiData.method,
                url: apiData.url,
                status: apiData.status,
                mime_type: apiData.mimeType,
                request_headers :apiData.requestHeaders,
                response_headers : apiData.responseHeaders,
                request_body :apiData.requestBody,
                response_body: apiData.responseBody
            };

        fetch("http://127.0.0.1:8000/api/captures", {
                method: "POST",
                headers: {
                    "Content-Type":"application/json"
                },
                body: JSON.stringify(apiPayload)
            })
            .then(function(response){
               if(!response.ok){
                throw new Error("Backend returned an error: "+ response.status)

               }

               return response.json();
            })
            .then(function (savedCapture){
                apiData.id = savedCapture.id;

                capturedApis.push(apiData);
                displayApis();

                console.log("API saved with ID: ",savedCapture.id);

            })
            .catch(function(error){
                console.error("Unable to save API capture: ",error);
            });
        });
    }
);
// Explain selected API using Gemini
explainButton.addEventListener("click", async function () {

    if (!selectedApi) {
        return;
    }

    explainButton.disabled = true;
    explainButton.textContent = "Analyzing...";
    aiResults.textContent = "Gemini is analyzing this API...";

    try {
        const response = await fetch(
            `http://127.0.0.1:8000/api/ai/explain/${selectedApi.id}`,
            {
                method: "POST"
            }
        );

        if (!response.ok) {
            throw new Error("AI analysis failed: " + response.status);
        }

        const result = await response.json();

        console.log("Gemini analysis:", result);

        aiResults.textContent = JSON.stringify(
            result.analysis,
            null,
            2
        );

    } catch (error) {
        console.error("AI analysis error:", error);
        aiResults.textContent = "Unable to analyze API: " + error.message;

    } finally {
        explainButton.disabled = false;
        explainButton.textContent = "Explain with AI";
    }
});

// Clear captured API calls
clearButton.addEventListener("click", function () {
    capturedApis = [];
    selectedApi=null;

    explainButton.disabled=true;
    explainButton.textContent ="Explain with AI";

    aiResults.innerHTML="";
    apiDetails.innerHTML="<p> Select an API call to inspect its details.</p>";

    displayApis();
});