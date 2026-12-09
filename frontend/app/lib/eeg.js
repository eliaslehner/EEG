export const MOTOR_CHANNELS = ['C3', 'Cz', 'C4'];
export const DEFAULT_BASELINE_WINDOW = [-0.5, 0.0];

export function activeChannelsFor(channelMode, allChannels) {
    if (channelMode === 'motor') {
        return allChannels.filter((ch) => MOTOR_CHANNELS.includes(ch));
    }
    if (channelMode === 'all' || channelMode === 'all_individual') {
        return allChannels;
    }
    return allChannels.includes(channelMode) ? [channelMode] : allChannels;
}

export function getBaselineWindow(eegData) {
    const raw = eegData?.trial_timeline?.baseline;
    if (
        Array.isArray(raw)
        && raw.length >= 2
        && Number.isFinite(raw[0])
        && Number.isFinite(raw[1])
        && raw[0] < raw[1]
    ) {
        return [raw[0], raw[1]];
    }
    return DEFAULT_BASELINE_WINDOW;
}

function formatSec(value) {
    const n = Number(value);
    if (!Number.isFinite(n)) return '0.0';
    const s = String(n);
    return s.includes('.') ? s : n.toFixed(1);
}

export function formatBaselineWindow(eegData) {
    const [start, end] = getBaselineWindow(eegData);
    return `[${formatSec(start)}, ${formatSec(end)}) s`;
}
