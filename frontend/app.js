// ============================================================
// JARVIS - FRONTEND APP.JS
// ============================================================

const API_BASE = "";

let authToken = localStorage.getItem("jarvis_token");
let currentUser = null;
let currentConversationId = null;

let uploadedFiles = [];
let selectedFile = null;


// ============================================================
// DOM ELEMENTS
// ============================================================

const loginScreen =
    document.getElementById("loginScreen");

const registerScreen =
    document.getElementById("registerScreen");

const appScreen =
    document.getElementById("appScreen");


// Authentication
const loginEmail =
    document.getElementById("loginEmail");

const loginPassword =
    document.getElementById("loginPassword");

const loginButton =
    document.getElementById("loginButton");

const loginError =
    document.getElementById("loginError");

const registerName =
    document.getElementById("registerName");

const registerEmail =
    document.getElementById("registerEmail");

const registerPassword =
    document.getElementById("registerPassword");

const registerButton =
    document.getElementById("registerButton");

const registerError =
    document.getElementById("registerError");

const showRegister =
    document.getElementById("showRegister");

const showLogin =
    document.getElementById("showLogin");


// User
const profileButton =
    document.getElementById("profileButton");

const profileName =
    document.getElementById("profileName");

const profileAvatar =
    document.getElementById("profileAvatar");

const logoutButton =
    document.getElementById("logoutButton");


// Conversations
const newChatButton =
    document.getElementById("newChatButton");

const conversationList =
    document.getElementById("conversationList");


// Chat
const chatArea =
    document.getElementById("chatArea");

const chatContent =
    document.getElementById("chatContent");

const messageInput =
    document.getElementById("messageInput");

const sendButton =
    document.getElementById("sendButton");


// Files
const uploadedFilesList =
    document.getElementById("uploadedFilesList");

const noFilesMessage =
    document.getElementById("noFilesMessage");

const sidebarUploadButton =
    document.getElementById("sidebarUploadButton");

const selectedFileBar =
    document.getElementById("selectedFileBar");

const selectedFileName =
    document.getElementById("selectedFileName");

const clearSelectedFile =
    document.getElementById("clearSelectedFile");


// Upload
const uploadButton =
    document.getElementById("uploadButton");

const uploadModal =
    document.getElementById("uploadModal");

const uploadClose =
    document.getElementById("uploadClose");

const fileInput =
    document.getElementById("fileInput");

const uploadSubmit =
    document.getElementById("uploadSubmit");

const uploadStatus =
    document.getElementById("uploadStatus");


// Profile modal
const profileModal =
    document.getElementById("profileModal");

const profileClose =
    document.getElementById("profileClose");

const modalProfileAvatar =
    document.getElementById("modalProfileAvatar");

const modalProfileName =
    document.getElementById("modalProfileName");

const modalProfileEmail =
    document.getElementById("modalProfileEmail");

const settingsButton =
    document.getElementById("settingsButton");


// Settings modal
const settingsModal =
    document.getElementById("settingsModal");

const settingsClose =
    document.getElementById("settingsClose");


// ============================================================
// START
// ============================================================

document.addEventListener(
    "DOMContentLoaded",
    initializeApp
);


async function initializeApp() {

    setupEventListeners();

    if (!authToken) {

        showLogin();

        return;
    }

    await loadUser();
}


// ============================================================
// EVENT LISTENERS
// ============================================================

function setupEventListeners() {

    // Login
    if (loginButton) {
        loginButton.addEventListener(
            "click",
            login
        );
    }

    if (loginPassword) {
        loginPassword.addEventListener(
            "keydown",
            function(event) {

                if (event.key === "Enter") {
                    login();
                }

            }
        );
    }


    // Register
    if (registerButton) {
        registerButton.addEventListener(
            "click",
            register
        );
    }

    if (registerPassword) {
        registerPassword.addEventListener(
            "keydown",
            function(event) {

                if (event.key === "Enter") {
                    register();
                }

            }
        );
    }


    // Login/Register switch
    if (showRegister) {

        showRegister.addEventListener(
            "click",
            function() {

                showRegisterScreen();

            }
        );
    }


    if (showLogin) {

        showLogin.addEventListener(
            "click",
            function() {

                showLoginScreen();

            }
        );
    }


    // Logout
    if (logoutButton) {

        logoutButton.addEventListener(
            "click",
            logout
        );
    }


    // New chat
    if (newChatButton) {

        newChatButton.addEventListener(
            "click",
            createNewChat
        );
    }


    // Send message
    if (sendButton) {

        sendButton.addEventListener(
            "click",
            sendMessage
        );
    }


    if (messageInput) {

        messageInput.addEventListener(
            "keydown",
            function(event) {

                if (
                    event.key === "Enter" &&
                    !event.shiftKey
                ) {

                    event.preventDefault();

                    sendMessage();
                }

            }
        );


        // Auto resize textarea
        messageInput.addEventListener(
            "input",
            function() {

                this.style.height = "auto";

                this.style.height =
                    Math.min(
                        this.scrollHeight,
                        130
                    ) + "px";
            }
        );
    }


    // Upload from input
    if (uploadButton) {

        uploadButton.addEventListener(
            "click",
            openUploadModal
        );
    }


    // Upload from sidebar
    if (sidebarUploadButton) {

        sidebarUploadButton.addEventListener(
            "click",
            openUploadModal
        );
    }


    // Close upload popup
    if (uploadClose) {

        uploadClose.addEventListener(
            "click",
            closeUploadModal
        );
    }


    // Upload
    if (uploadSubmit) {

        uploadSubmit.addEventListener(
            "click",
            uploadDocument
        );
    }


    // Clear selected file
    if (clearSelectedFile) {

        clearSelectedFile.addEventListener(
            "click",
            clearSelectedDocument
        );
    }


    // Profile
    if (profileButton) {

        profileButton.addEventListener(
            "click",
            openProfileModal
        );
    }


    if (profileClose) {

        profileClose.addEventListener(
            "click",
            closeProfileModal
        );
    }


    // Settings
    if (settingsButton) {

        settingsButton.addEventListener(
            "click",
            openSettingsModal
        );
    }


    if (settingsClose) {

        settingsClose.addEventListener(
            "click",
            closeSettingsModal
        );
    }


    // Close modals by clicking outside
    if (uploadModal) {

        uploadModal.addEventListener(
            "click",
            function(event) {

                if (
                    event.target ===
                    uploadModal
                ) {

                    closeUploadModal();
                }

            }
        );
    }


    if (profileModal) {

        profileModal.addEventListener(
            "click",
            function(event) {

                if (
                    event.target ===
                    profileModal
                ) {

                    closeProfileModal();
                }

            }
        );
    }


    if (settingsModal) {

        settingsModal.addEventListener(
            "click",
            function(event) {

                if (
                    event.target ===
                    settingsModal
                ) {

                    closeSettingsModal();
                }

            }
        );
    }


    // Escape key
    document.addEventListener(
        "keydown",
        function(event) {

            if (event.key === "Escape") {

                closeUploadModal();

                closeProfileModal();

                closeSettingsModal();
            }

        }
    );
}


// ============================================================
// SCREEN CONTROL
// ============================================================

function showLoginScreen() {

    loginScreen.classList.remove(
        "hidden"
    );

    registerScreen.classList.add(
        "hidden"
    );

    appScreen.classList.add(
        "hidden"
    );
}


function showRegisterScreen() {

    loginScreen.classList.add(
        "hidden"
    );

    registerScreen.classList.remove(
        "hidden"
    );

    appScreen.classList.add(
        "hidden"
    );
}


function showAppScreen() {

    loginScreen.classList.add(
        "hidden"
    );

    registerScreen.classList.add(
        "hidden"
    );

    appScreen.classList.remove(
        "hidden"
    );
}


// ============================================================
// LOGIN
// ============================================================

async function login() {

    const email =
        loginEmail.value.trim();

    const password =
        loginPassword.value;


    loginError.textContent = "";


    if (!email || !password) {

        loginError.textContent =
            "Please enter email and password.";

        return;
    }


    loginButton.disabled = true;

    loginButton.textContent =
        "Signing in...";


    try {

        const response =
            await fetch(
                `${API_BASE}/auth/login`,
                {
                    method: "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body: JSON.stringify({
                        email: email,
                        password: password
                    })
                }
            );


        const data =
            await response.json();


        if (!response.ok) {

            loginError.textContent =
                data.detail ||
                "Login failed.";

            return;
        }


        authToken =
            data.access_token;


        localStorage.setItem(
            "jarvis_token",
            authToken
        );


        await loadUser();

    } catch (error) {

        console.error(
            "Login error:",
            error
        );

        loginError.textContent =
            "Unable to connect to JARVIS.";

    } finally {

        loginButton.disabled = false;

        loginButton.textContent =
            "Sign In";
    }
}


// ============================================================
// REGISTER
// ============================================================

async function register() {

    const name =
        registerName.value.trim();

    const email =
        registerEmail.value.trim();

    const password =
        registerPassword.value;


    registerError.textContent = "";


    if (
        !name ||
        !email ||
        !password
    ) {

        registerError.textContent =
            "Please fill all fields.";

        return;
    }


    if (password.length < 8) {

        registerError.textContent =
            "Password must be at least 8 characters.";

        return;
    }


    registerButton.disabled = true;

    registerButton.textContent =
        "Creating...";


    try {

        const response =
            await fetch(
                `${API_BASE}/auth/register`,
                {
                    method: "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body: JSON.stringify({
                        name: name,
                        email: email,
                        password: password
                    })
                }
            );


        const data =
            await response.json();


        if (!response.ok) {

            registerError.textContent =
                data.detail ||
                "Registration failed.";

            return;
        }


        alert(
            "Account created successfully. Please sign in."
        );


        registerName.value = "";
        registerEmail.value = "";
        registerPassword.value = "";


        showLoginScreen();

    } catch (error) {

        console.error(
            "Register error:",
            error
        );

        registerError.textContent =
            "Unable to connect to JARVIS.";

    } finally {

        registerButton.disabled = false;

        registerButton.textContent =
            "Create Account";
    }
}


// ============================================================
// LOAD USER
// ============================================================

async function loadUser() {

    try {

        const response =
            await fetch(
                `${API_BASE}/me`,
                {
                    headers: authHeaders()
                }
            );


        if (!response.ok) {

            logoutLocal();

            return;
        }


        const data =
            await response.json();


        currentUser =
            data.user;


        updateUserUI();


        showAppScreen();


        await loadConversations();

        await loadUploadedFiles();


        renderWelcome();


    } catch (error) {

        console.error(
            "Load user error:",
            error
        );

        logoutLocal();
    }
}


// ============================================================
// USER UI
// ============================================================

function updateUserUI() {

    if (!currentUser) {
        return;
    }


    const name =
        currentUser.name ||
        "User";


    const firstLetter =
        name.charAt(0).toUpperCase();


    if (profileName) {

        profileName.textContent =
            name;
    }


    if (profileAvatar) {

        profileAvatar.textContent =
            firstLetter;
    }


    if (modalProfileName) {

        modalProfileName.textContent =
            name;
    }


    if (modalProfileEmail) {

        modalProfileEmail.textContent =
            currentUser.email;
    }


    if (modalProfileAvatar) {

        modalProfileAvatar.textContent =
            firstLetter;
    }
}


// ============================================================
// LOGOUT
// ============================================================

async function logout() {

    try {

        await fetch(
            `${API_BASE}/auth/logout`,
            {
                method: "POST",

                headers: authHeaders()
            }
        );

    } catch (error) {

        console.error(
            "Logout error:",
            error
        );
    }


    logoutLocal();
}


function logoutLocal() {

    localStorage.removeItem(
        "jarvis_token"
    );


    authToken = null;

    currentUser = null;

    currentConversationId = null;

    uploadedFiles = [];

    selectedFile = null;


    if (conversationList) {

        conversationList.innerHTML = "";
    }


    if (uploadedFilesList) {

        uploadedFilesList.innerHTML = "";
    }


    showLoginScreen();
}


// ============================================================
// AUTH HEADERS
// ============================================================

function authHeaders() {

    return {
        "Authorization":
            `Bearer ${authToken}`
    };
}


// ============================================================
// CONVERSATIONS
// ============================================================

async function loadConversations() {

    try {

        const response =
            await fetch(
                `${API_BASE}/conversations`,
                {
                    headers:
                        authHeaders()
                }
            );


        if (!response.ok) {
            return;
        }


        const data =
            await response.json();


        renderConversations(
            data.conversations || []
        );

    } catch (error) {

        console.error(
            "Conversation loading error:",
            error
        );
    }
}


// ============================================================
// RENDER CONVERSATIONS
// ============================================================

function renderConversations(
    conversations
) {

    if (!conversationList) {
        return;
    }


    conversationList.innerHTML = "";


    if (!conversations.length) {
        return;
    }


    conversations.forEach(
        function(conversation) {

            const item =
                document.createElement(
                    "div"
                );


            item.className =
                "conversation-item";


            if (
                currentConversationId ===
                conversation.id
            ) {

                item.classList.add(
                    "active"
                );
            }


            item.dataset.id =
                conversation.id;


            item.innerHTML = `
                <div class="conversation-title">
                    ${escapeHtml(
                        conversation.title ||
                        "New Chat"
                    )}
                </div>
            `;


            item.addEventListener(
                "click",
                function() {

                    openConversation(
                        conversation.id
                    );
                }
            );


            conversationList.appendChild(
                item
            );
        }
    );
}


// ============================================================
// CREATE NEW CHAT
// ============================================================

function createNewChat() {

    currentConversationId = null;

    selectedFile = null;

    updateSelectedFileUI();

    renderWelcome();

    messageInput.value = "";

    messageInput.style.height =
        "auto";

    messageInput.focus();


    document
        .querySelectorAll(
            ".conversation-item"
        )
        .forEach(
            function(item) {

                item.classList.remove(
                    "active"
                );
            }
        );
}


// ============================================================
// OPEN CONVERSATION
// ============================================================

async function openConversation(
    conversationId
) {

    try {

        const response =
            await fetch(
                `${API_BASE}/conversations/${conversationId}`,
                {
                    headers:
                        authHeaders()
                }
            );


        if (!response.ok) {

            return;
        }


        const data =
            await response.json();


        currentConversationId =
            conversationId;


        chatContent.innerHTML = "";


        const messages =
            data.messages || [];


        if (!messages.length) {

            renderWelcome();

        } else {

            messages.forEach(
                function(message) {

                    addMessage(
                        message.role,
                        message.content,
                        message.sources || []
                    );
                }
            );
        }


        await loadConversations();


        chatArea.scrollTop =
            chatArea.scrollHeight;


    } catch (error) {

        console.error(
            "Open conversation error:",
            error
        );
    }
}


// ============================================================
// WELCOME
// ============================================================

function renderWelcome() {

    chatContent.innerHTML = `
        <div class="welcome-message">

            <div class="welcome-icon">
                J
            </div>

            <h1>
                How can I help you?
            </h1>

            <p>
                Ask JARVIS questions, analyze
                your documents, perform
                calculations, or have a
                general conversation.
            </p>

        </div>
    `;
}


// ============================================================
// SEND MESSAGE
// ============================================================

async function sendMessage() {

    const question =
        messageInput.value.trim();


    if (!question) {
        return;
    }


    messageInput.value = "";

    messageInput.style.height =
        "auto";


    addMessage(
        "user",
        question,
        []
    );


    showTyping();


    sendButton.disabled = true;


    try {

        const response =
            await fetch(
                `${API_BASE}/chat`,
                {
                    method: "POST",

                    headers: {
                        "Content-Type":
                            "application/json",

                        "Authorization":
                            `Bearer ${authToken}`
                    },

                    body: JSON.stringify({

                        question:
                            question,

                        conversation_id:
                            currentConversationId,

                        filename:
                            selectedFile
                                ? selectedFile.filename
                                : null
                    })
                }
            );


        const data =
            await response.json();


        removeTyping();


        if (!response.ok) {

            addMessage(
                "assistant",
                data.detail ||
                "Something went wrong.",
                []
            );

            return;
        }


        currentConversationId =
            data.conversation_id;


        addMessage(
            "assistant",
            data.answer ||
            "No answer returned.",
            data.sources || []
        );


        await loadConversations();


    } catch (error) {

        console.error(
            "Chat error:",
            error
        );


        removeTyping();


        addMessage(
            "assistant",
            "Unable to connect to JARVIS.",
            []
        );

    } finally {

        sendButton.disabled = false;

        messageInput.focus();
    }
}


// ============================================================
// ADD MESSAGE
// ============================================================

function addMessage(
    role,
    content,
    sources
) {

    const welcome =
        chatContent.querySelector(
            ".welcome-message"
        );


    if (welcome) {
        welcome.remove();
    }


    const message =
        document.createElement(
            "div"
        );


    if (role === "user") {

        message.className =
            "message message-user";

    } else {

        message.className =
            "message message-assistant";
    }


    const label =
        document.createElement(
            "div"
        );


    label.className =
        "message-label";


    label.textContent =
        role === "user"
            ? "You"
            : "JARVIS";


    message.appendChild(
        label
    );


    const contentDiv =
        document.createElement(
            "div"
        );


    contentDiv.className =
        "message-content";


    contentDiv.innerHTML =
        formatMessage(content);


    message.appendChild(
        contentDiv
    );


    if (
        role === "assistant" &&
        sources &&
        sources.length
    ) {

        const sourcesDiv =
            document.createElement(
                "div"
            );


        sourcesDiv.className =
            "sources";


        const title =
            document.createElement(
                "div"
            );


        title.className =
            "sources-title";


        title.textContent =
            "Sources";


        sourcesDiv.appendChild(
            title
        );


        sources.forEach(
            function(source) {

                const item =
                    document.createElement(
                        "div"
                    );


                item.className =
                    "source-item";


                item.textContent =
                    source;


                sourcesDiv.appendChild(
                    item
                );
            }
        );


        message.appendChild(
            sourcesDiv
        );
    }


    chatContent.appendChild(
        message
    );


    setTimeout(
        function() {

            chatArea.scrollTop =
                chatArea.scrollHeight;

        },
        20
    );
}


// ============================================================
// FORMAT MESSAGE
// ============================================================

function formatMessage(text) {

    if (!text) {
        return "";
    }


    let result =
        escapeHtml(text);


    result =
        result.replace(
            /\*\*(.*?)\*\*/g,
            "<strong>$1</strong>"
        );


    result =
        result.replace(
            /\n/g,
            "<br>"
        );


    return result;
}


// ============================================================
// ESCAPE HTML
// ============================================================

function escapeHtml(text) {

    const div =
        document.createElement(
            "div"
        );


    div.textContent =
        text;


    return div.innerHTML;
}


// ============================================================
// TYPING
// ============================================================

function showTyping() {

    removeTyping();


    const typing =
        document.createElement(
            "div"
        );


    typing.id =
        "typingIndicator";


    typing.className =
        "message message-assistant";


    typing.innerHTML = `
        <div class="message-label">
            JARVIS
        </div>

        <div class="message-content">
            <div class="typing-indicator">

                <span class="typing-dot"></span>
                <span class="typing-dot"></span>
                <span class="typing-dot"></span>

            </div>
        </div>
    `;


    chatContent.appendChild(
        typing
    );


    chatArea.scrollTop =
        chatArea.scrollHeight;
}


function removeTyping() {

    const typing =
        document.getElementById(
            "typingIndicator"
        );


    if (typing) {
        typing.remove();
    }
}


// ============================================================
// UPLOAD MODAL
// ============================================================

function openUploadModal() {

    if (!uploadModal) {
        return;
    }


    uploadModal.classList.remove(
        "hidden"
    );


    uploadStatus.textContent = "";

    fileInput.value = "";


    setTimeout(
        function() {

            fileInput.focus();

        },
        50
    );
}


function closeUploadModal() {

    if (!uploadModal) {
        return;
    }


    uploadModal.classList.add(
        "hidden"
    );


    uploadStatus.textContent = "";

    fileInput.value = "";
}


// ============================================================
// UPLOAD DOCUMENT
// ============================================================

async function uploadDocument() {

    const file =
        fileInput.files[0];


    if (!file) {

        uploadStatus.textContent =
            "Please select a PDF or TXT file.";

        return;
    }


    const filename =
        file.name.toLowerCase();


    if (
        !filename.endsWith(".pdf") &&
        !filename.endsWith(".txt")
    ) {

        uploadStatus.textContent =
            "Only PDF and TXT files are supported.";

        return;
    }


    const formData =
        new FormData();


    formData.append(
        "file",
        file
    );


    uploadSubmit.disabled = true;

    uploadSubmit.textContent =
        "Uploading...";


    uploadStatus.textContent =
        "Uploading and indexing document...";


    try {

        const response =
            await fetch(
                `${API_BASE}/upload`,
                {
                    method: "POST",

                    headers:
                        authHeaders(),

                    body: formData
                }
            );


        const data =
            await response.json();


        if (!response.ok) {

            uploadStatus.textContent =
                data.detail ||
                "Upload failed.";

            return;
        }


        // ====================================================
        // SUCCESS
        // ====================================================

        uploadStatus.textContent =
            "Upload successful!";


        // Close popup automatically
        closeUploadModal();


        // Reload backend files
        await loadUploadedFiles();


        // Automatically select uploaded file
        const newFile =
            uploadedFiles.find(
                function(item) {

                    return (
                        item.id ===
                        data.document_id
                    );
                }
            );


        if (newFile) {

            selectFile(
                newFile
            );

        } else {

            // Fallback by filename
            const sameFile =
                uploadedFiles.find(
                    function(item) {

                        return (
                            item.filename ===
                            data.filename
                        );
                    }
                );


            if (sameFile) {

                selectFile(
                    sameFile
                );
            }
        }


    } catch (error) {

        console.error(
            "Upload error:",
            error
        );


        uploadStatus.textContent =
            "Unable to connect to JARVIS.";

    } finally {

        uploadSubmit.disabled =
            false;

        uploadSubmit.textContent =
            "Upload Document";
    }
}


// ============================================================
// LOAD DOCUMENTS
// ============================================================

async function loadUploadedFiles() {

    try {

        const response =
            await fetch(
                `${API_BASE}/documents`,
                {
                    headers:
                        authHeaders()
                }
            );


        if (!response.ok) {

            console.error(
                "Failed to load documents."
            );

            return;
        }


        const data =
            await response.json();


        uploadedFiles =
            data.documents || [];


        renderUploadedFiles();


    } catch (error) {

        console.error(
            "Document loading error:",
            error
        );
    }
}


// ============================================================
// RENDER DOCUMENTS
// ============================================================

function renderUploadedFiles() {

    if (!uploadedFilesList) {
        return;
    }


    uploadedFilesList.innerHTML = "";


    if (!uploadedFiles.length) {

        if (noFilesMessage) {

            noFilesMessage.style.display =
                "block";


            uploadedFilesList.appendChild(
                noFilesMessage
            );
        }


        return;
    }


    if (noFilesMessage) {

        noFilesMessage.style.display =
            "none";
    }


    uploadedFiles.forEach(
        function(file) {

            const item =
                document.createElement(
                    "div"
                );


            item.className =
                "uploaded-file-item";


            item.dataset.id =
                file.id;


            if (
                selectedFile &&
                selectedFile.id === file.id
            ) {

                item.classList.add(
                    "selected"
                );
            }


            // File icon
            const icon =
                document.createElement(
                    "div"
                );


            icon.className =
                "uploaded-file-icon";


            icon.textContent =
                file.filename
                    .toLowerCase()
                    .endsWith(".pdf")
                    ? "📄"
                    : "📝";


            // File information
            const info =
                document.createElement(
                    "div"
                );


            info.className =
                "uploaded-file-info";


            const name =
                document.createElement(
                    "div"
                );


            name.className =
                "uploaded-file-name";


            name.textContent =
                file.filename;


            info.appendChild(
                name
            );


            // Selected indicator
            if (
                selectedFile &&
                selectedFile.id === file.id
            ) {

                const selected =
                    document.createElement(
                        "div"
                    );


                selected.className =
                    "selected-file-label";


                selected.textContent =
                    "✓ Selected";


                info.appendChild(
                    selected
                );
            }


            // Delete button
            const deleteButton =
                document.createElement(
                    "button"
                );


            deleteButton.type =
                "button";


            deleteButton.className =
                "delete-file-button";


            deleteButton.textContent =
                "×";


            deleteButton.title =
                "Delete document";


            deleteButton.addEventListener(
                "click",
                function(event) {

                    event.stopPropagation();

                    deleteUploadedFile(
                        file
                    );
                }
            );


            item.appendChild(
                icon
            );


            item.appendChild(
                info
            );


            item.appendChild(
                deleteButton
            );


            item.addEventListener(
                "click",
                function() {

                    selectFile(
                        file
                    );
                }
            );


            uploadedFilesList.appendChild(
                item
            );
        }
    );
}


// ============================================================
// SELECT FILE
// ============================================================

function selectFile(file) {

    selectedFile =
        file;


    console.log(
        "[JARVIS] Selected file:",
        file.filename
    );


    updateSelectedFileUI();


    renderUploadedFiles();


    if (messageInput) {
        messageInput.focus();
    }
}


// ============================================================
// UPDATE SELECTED FILE
// ============================================================

function updateSelectedFileUI() {

    if (!selectedFile) {

        if (selectedFileBar) {

            selectedFileBar.classList.add(
                "hidden"
            );
        }


        if (selectedFileName) {

            selectedFileName.textContent =
                "No file selected";
        }


        return;
    }


    // Show selected file bar
    if (selectedFileBar) {

        selectedFileBar.classList.remove(
            "hidden"
        );
    }


    // Show exact filename
    if (selectedFileName) {

        selectedFileName.textContent =
            selectedFile.filename;
    }


    // Highlight sidebar file
    document
        .querySelectorAll(
            ".uploaded-file-item"
        )
        .forEach(
            function(item) {

                const itemId =
                    Number(
                        item.dataset.id
                    );


                if (
                    itemId ===
                    selectedFile.id
                ) {

                    item.classList.add(
                        "selected"
                    );

                } else {

                    item.classList.remove(
                        "selected"
                    );
                }
            }
        );
}


// ============================================================
// CLEAR SELECTED FILE
// ============================================================

function clearSelectedDocument() {

    selectedFile =
        null;


    updateSelectedFileUI();


    renderUploadedFiles();


    messageInput.focus();
}


// ============================================================
// DELETE DOCUMENT
// ============================================================

async function deleteUploadedFile(
    file
) {

    const confirmed =
        confirm(
            `Delete "${file.filename}"?`
        );


    if (!confirmed) {
        return;
    }


    try {

        const response =
            await fetch(
                `${API_BASE}/documents/${file.id}`,
                {
                    method: "DELETE",

                    headers:
                        authHeaders()
                }
            );


        const data =
            await response.json();


        if (!response.ok) {

            alert(
                data.detail ||
                "Unable to delete document."
            );

            return;
        }


        // Clear selection if this was selected
        if (
            selectedFile &&
            selectedFile.id === file.id
        ) {

            selectedFile =
                null;
        }


        await loadUploadedFiles();


        updateSelectedFileUI();


    } catch (error) {

        console.error(
            "Delete error:",
            error
        );


        alert(
            "Unable to delete document."
        );
    }
}


// ============================================================
// PROFILE MODAL
// ============================================================

function openProfileModal() {

    if (profileModal) {

        profileModal.classList.remove(
            "hidden"
        );
    }
}


function closeProfileModal() {

    if (profileModal) {

        profileModal.classList.add(
            "hidden"
        );
    }
}


// ============================================================
// SETTINGS MODAL
// ============================================================

function openSettingsModal() {

    closeProfileModal();


    if (settingsModal) {

        settingsModal.classList.remove(
            "hidden"
        );
    }
}


function closeSettingsModal() {

    if (settingsModal) {

        settingsModal.classList.add(
            "hidden"
        );
    }
}


// ============================================================
// END
// ============================================================