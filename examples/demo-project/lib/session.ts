import bcrypt from "bcryptjs";

const users = new Map<string, string>(); // email -> bcrypt hash

export async function verifyPassword(email: string, password: string) {
  const hash = users.get(email);
  return hash ? bcrypt.compare(password, hash) : false;
}
