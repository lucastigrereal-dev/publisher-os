import jwt from 'jsonwebtoken'

const SECRET = process.env.JWT_SECRET
if (!SECRET) {
  throw new Error('JWT_SECRET env var nao configurado!')
}

const ALGORITHM = 'HS256'

interface TokenPayload {
  sub: string
  scopes: string[]
  type: 'service' | 'user'
  iat: number
  exp: number
  email?: string
}

export function verifyInternalToken(token: string): TokenPayload {
  return jwt.verify(token, SECRET as string, { algorithms: [ALGORITHM] }) as unknown as TokenPayload
}

export function createServiceToken(serviceName: string): string {
  const payload: Partial<TokenPayload> = {
    sub: `service:${serviceName}`,
    scopes: ['internal'],
    type: 'service',
    iat: Math.floor(Date.now() / 1000),
    exp: Math.floor(Date.now() / 1000) + 86400
  }
  return jwt.sign(payload, SECRET as string, { algorithm: ALGORITHM })
}
