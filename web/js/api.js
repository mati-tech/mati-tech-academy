// All calls to the Academy server go through here.

export class ApiError extends Error {
  constructor(status, message) { super(message); this.status = status; }
}

async function request(method, path, body, isForm = false) {
  const opts = { method, headers: { "X-Requested-With": "mt" }, credentials: "same-origin" };
  if (body !== undefined) {
    if (isForm) opts.body = body;
    else { opts.body = JSON.stringify(body); opts.headers["Content-Type"] = "application/json"; }
  }
  let res;
  try {
    res = await fetch(path, opts);
  } catch (e) {
    throw new ApiError(0, "No connection to the Academy. Check your internet and try again.");
  }
  const text = await res.text();
  let data = null;
  try { data = text ? JSON.parse(text) : null; } catch (e) { data = null; }
  if (!res.ok) throw new ApiError(res.status, (data && data.error) || `Something went wrong (error ${res.status}).`);
  return data;
}

export const api = {
  get: (p) => request("GET", p),
  post: (p, b = {}) => request("POST", p, b),
  put: (p, b = {}) => request("PUT", p, b),
  patch: (p, b = {}) => request("PATCH", p, b),
  del: (p) => request("DELETE", p),
  upload(file, scope, courseId) {
    const fd = new FormData();
    fd.append("scope", scope);
    fd.append("course_id", courseId);
    fd.append("file", file);
    return request("POST", "/api/files", fd, true);
  },
};

export const fileUrl = (id) => `/api/files/${id}`;
