declare class WhatsAppNotifier {
    private sock;
    private myJid;
    private isConnected;
    private queue;
    constructor(phoneNumber: string);
    connect(): Promise<void>;
    send(text: string): Promise<boolean>;
    private _send;
    notifyPublished(postId: string, accountName: string): Promise<void>;
    notifyFailed(postId: string, error: string): Promise<void>;
}
export declare const whatsapp: WhatsAppNotifier | null;
export {};
//# sourceMappingURL=whatsapp.d.ts.map