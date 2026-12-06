const LOCAL_HOSTS = ['localhost', '127.0.0.1', '::1'];
const HOST = window.location.hostname;
const IS_LOCAL_FLASK = LOCAL_HOSTS.includes(HOST) && window.location.port !== '3000';
const API_BASE_URL = IS_LOCAL_FLASK ? 'http://127.0.0.1:5000/api' : '/api';
