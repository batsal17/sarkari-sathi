const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

export async function sendMessage(message: string, sessionId?: string) {
  const response = await fetch(`${API_BASE_URL}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, session_id: sessionId })
  });

  if (!response.ok) {
    throw new Error("Failed to send message");
  }

  return response.json();
}

export async function clearChatHistory(sessionId?: string) {
  const response = await fetch(`${API_BASE_URL}/clear-history`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ session_id: sessionId })
  });

  if (!response.ok) {
    throw new Error("Failed to clear chat history");
  }

  return response.json();
}

// Transliterate/translate form field values (English -> Nepali) for the nibedan
// letter generators. Returns the translated fields, or the originals on failure.
export async function translateFields(
  fields: Record<string, string>
): Promise<Record<string, string>> {
  const response = await fetch(`${API_BASE_URL}/translate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ fields })
  });

  if (!response.ok) {
    throw new Error("Failed to translate");
  }

  const data = await response.json();
  return data.fields ?? fields;
}
