import { Worker } from 'bullmq';
interface PublishJobData {
    accountId: string;
    postData: {
        id: string;
        caption: string;
        mediaUrl: string;
        mediaType: 'IMAGE' | 'VIDEO' | 'CAROUSEL';
    };
}
declare const worker: Worker<PublishJobData, any, string>;
export default worker;
//# sourceMappingURL=worker.d.ts.map