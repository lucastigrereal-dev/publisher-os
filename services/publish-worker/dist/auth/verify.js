import jwt from 'jsonwebtoken';
const SECRET = process.env.JWT_SECRET;
if (!SECRET) {
    throw new Error('JWT_SECRET env var nao configurado!');
}
const ALGORITHM = 'HS256';
export function verifyInternalToken(token) {
    return jwt.verify(token, SECRET, { algorithms: [ALGORITHM] });
}
export function createServiceToken(serviceName) {
    const payload = {
        sub: `service:${serviceName}`,
        scopes: ['internal'],
        type: 'service',
        iat: Math.floor(Date.now() / 1000),
        exp: Math.floor(Date.now() / 1000) + 86400
    };
    return jwt.sign(payload, SECRET, { algorithm: ALGORITHM });
}
//# sourceMappingURL=verify.js.map