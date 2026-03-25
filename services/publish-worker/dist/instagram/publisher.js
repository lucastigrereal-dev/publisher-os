export class InstagramPublisher {
    accessToken;
    igUserId;
    baseUrl = 'https://graph.facebook.com/v21.0';
    constructor(accessToken, igUserId) {
        this.accessToken = accessToken;
        this.igUserId = igUserId;
    }
    async publishPost(input) {
        const containerId = await this.createContainer(input);
        await this.pollContainerStatus(containerId, input.mediaType);
        const igMediaId = await this.publishContainer(containerId);
        return { igMediaId, containerId };
    }
    async createContainer(input) {
        const params = new URLSearchParams({ caption: input.caption, access_token: this.accessToken });
        if (input.mediaType === 'IMAGE')
            params.append('image_url', input.mediaUrl);
        else if (input.mediaType === 'VIDEO') {
            params.append('video_url', input.mediaUrl);
            params.append('media_type', 'REELS');
        }
        const response = await fetch(`${this.baseUrl}/${this.igUserId}/media`, { method: 'POST', body: params });
        if (!response.ok)
            throw new Error(`Erro ao criar container: ${await response.text()}`);
        const data = (await response.json());
        return data.id;
    }
    async pollContainerStatus(containerId, mediaType) {
        const config = {
            IMAGE: { interval: 5000, maxAttempts: 12 },
            VIDEO: { interval: 15000, maxAttempts: 40 },
            CAROUSEL: { interval: 10000, maxAttempts: 18 }
        };
        const { interval, maxAttempts } = config[mediaType];
        for (let attempt = 0; attempt < maxAttempts; attempt++) {
            await new Promise((resolve) => setTimeout(resolve, interval));
            const response = await fetch(`${this.baseUrl}/${containerId}?fields=status_code&access_token=${this.accessToken}`);
            if (!response.ok)
                throw new Error('Erro ao buscar status do container');
            const data = (await response.json());
            if (data.status_code === 'FINISHED')
                return;
            if (data.status_code === 'ERROR')
                throw new Error(`Container ${containerId} falhou no processamento`);
        }
        throw new Error(`Container ${containerId} timeout`);
    }
    async publishContainer(containerId) {
        const params = new URLSearchParams({ creation_id: containerId, access_token: this.accessToken });
        const response = await fetch(`${this.baseUrl}/${this.igUserId}/media_publish`, { method: 'POST', body: params });
        if (!response.ok)
            throw new Error(`Erro ao publicar container: ${await response.text()}`);
        const data = (await response.json());
        return data.id;
    }
}
//# sourceMappingURL=publisher.js.map