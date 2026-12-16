// Independent cross-check with Node's built-in crypto (not used to build anything).
const crypto = require('crypto');
const key = Buffer.concat([Buffer.from('Hello!'), Buffer.from('deadbeef', 'hex')]);
const T = Math.floor(1797422407 / 30);
const c = Buffer.alloc(8); c.writeBigUInt64BE(BigInt(T));
const h = crypto.createHmac('sha1', key).update(c).digest();
const o = h[h.length - 1] & 0x0f;
const n = h.readUInt32BE(o) & 0x7fffffff;
console.log(`node crypto: T=${T} hmac=${h.toString('hex')} offset=${o} code=${String(n % 1e6).padStart(6, '0')}`);
