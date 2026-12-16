// Turn an Axios error into a message a person can read.
export function getErrorMessage(error) {
  if (!error.response) {
    return "Cannot reach the server. Please try again.";
  }
  const detail = error.response.data?.detail;
  if (typeof detail === "string") {
    return detail;
  }
  if (Array.isArray(detail) && detail.length > 0) {
    // Validation errors (422): show the first problem.
    return detail[0].msg;
  }
  return "Something went wrong.";
}
