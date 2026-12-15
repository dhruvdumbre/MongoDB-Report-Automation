const dbName = ProcessingInstruction.env.DB_Name || "insurance_demo";
const readerUser = ProcessingInstruction.env.READER_USER;
const readerPassword = ProcessingInstruction.env.READER_PASSWORD

dbName.getSiblingDB(dbName).createUser({
    user: readerUser,
    pwd: readerPassword,
    roles: [{ role: "read", db: dbName}],
});

print("Read-only user'" + readerUser + "'created on database'" + dbName + "'");
