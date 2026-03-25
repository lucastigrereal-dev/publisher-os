interface TokenPayload {
    sub: string;
    scopes: string[];
    type: 'service' | 'user';
    iat: number;
    exp: number;
    email?: string;
}
export declare function verifyInternalToken(token: string): TokenPayload;
export declare function createServiceToken(serviceName: string): string;
export {};
//# sourceMappingURL=verify.d.ts.map