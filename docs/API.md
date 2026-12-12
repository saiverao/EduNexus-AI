# Browser interfaces

No server endpoints are required. app/static/js/store.js dispatches local account, roster, course, history and dashboard operations. The /api strings used internally are local operation names. The only data requests fetch static JSON. Web Crypto, File, Blob, LocalStorage and SessionStorage provide the remaining browser services.
