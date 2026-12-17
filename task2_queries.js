// Run with:  mongosh clinic task2_queries.js
// CRUD demo uses its own collection so application data is not damaged.
const c = db.crud_demo; c.drop();
print('--- CREATE');
printjson(c.insertOne({patient: 'Sara', status: 'Pending', contact: {phone: '33112233'}, created: new Date()}));
printjson(c.insertMany([{patient: 'Ali', status: 'Pending', visits: 2}, {patient: 'Noor', status: 'Approved', visits: 1}]));
print('--- READ (equality match, field selection)');
printjson(c.find({status: 'Pending'}).toArray());
printjson(c.find({status: 'Pending'}, {patient: 1, status: 1, _id: 0}).toArray());
print('--- UPDATE one, many, replace');
printjson(c.updateOne({patient: 'Sara'}, {$set: {status: 'Approved'}}));
printjson(c.updateMany({status: 'Pending'}, {$set: {status: 'Cancelled'}}));
printjson(c.replaceOne({patient: 'Noor'}, {patient: 'Noor', status: 'Cancelled', note: 'replaced'}));
print('--- DELETE one, many');
printjson(c.deleteOne({patient: 'Sara'}));
printjson(c.deleteMany({status: 'Cancelled'}));

print('--- QUERY 1: slots for one doctor (uses unique_doctor_slot index)');
const s = db.appointments_timeslot.findOne();
if (s) printjson(db.appointments_timeslot.find({doctor_id: s.doctor_id, date: s.date}).sort({time: 1}).explain("executionStats"));

print('--- QUERY 2: pending appointments, newest first, BEFORE index');
const a = db.appointments_appointment;
try { a.dropIndex('status_created'); } catch (e) {}
printjson(a.find({status: 'Pending'}).sort({created: -1}).explain('executionStats'));
a.createIndex({status: 1, created: -1}, {name: 'status_created'});
print('--- QUERY 2 AFTER index');
printjson(a.find({status: 'Pending'}).sort({created: -1}).explain('executionStats'));
