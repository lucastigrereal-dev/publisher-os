export interface PublishPostInput {
    caption: string;
    mediaUrl: string;
    mediaType: 'IMAGE' | 'VIDEO' | 'CAROUSEL';
}
export interface PublishResult {
    igMediaId: string;
    containerId: string;
}
export declare class InstagramPublisher {
    private accessToken;
    private igUserId;
    private baseUrl;
    constructor(accessToken: string, igUserId: string);
    publishPost(input: PublishPostInput): Promise<PublishResult>;
    private createContainer;
    private pollContainerStatus;
    private publishContainer;
}
//# sourceMappingURL=publisher.d.ts.map