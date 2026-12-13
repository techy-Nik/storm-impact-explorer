import React, {Component} from 'react';
import PropTypes from 'prop-types';
import {select} from 'd3-selection';
import {arc} from 'd3-shape';
import {scaleSequential, scaleSequentialSqrt} from 'd3-scale';
import {interpolateRgbBasis} from 'd3-interpolate';
import {format} from 'd3-format';

const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const MONTHS_LONG = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August',
    'September', 'October', 'November', 'December'];

// One-hue sequential ramp (light = little, dark = a lot), steps 100-250-400-550-700 of the blue scale.
const RAMP = ['#cce3fd', '#84b9f3', '#338ced', '#1b64be', '#0e3d7e'];
const EMPTY = '#efefed'; // cells with nothing recorded
const INK = '#191919';
const INK_2 = '#666666';
const SURFACE = '#ffffff';
// Gap at 12 o'clock that holds the ring labels; December and January meet across it.
const GAP = (50 * Math.PI) / 180;

const pct = format('.0%');
const num = format(',.0f');

function formatValue(v, kind) {
    if (kind === 'usd') {
        if (v >= 1e9) return `$${(v / 1e9).toFixed(1)}B`;
        if (v >= 1e6) return `$${(v / 1e6).toFixed(1)}M`;
        if (v >= 1e3) return `$${(v / 1e3).toFixed(0)}K`;
        return `$${Math.round(v)}`;
    }
    return num(v);
}

/**
 * HazardClock is a radial heatmap. Months run clockwise around the circle (January
 * just right of 12 o'clock, December just left of it) and each ring is one hazard group.
 * A cell's shade shows how much of the chosen metric fell in that month: either its
 * share of the hazard's whole year (each ring's seasonal shape) or the absolute amount.
 * Hover a cell for details; click a cell, a ring label or a month label to select it.
 */
export default class HazardClock extends Component {
    constructor(props) {
        super(props);
        this.boxRef = React.createRef();
        this.svgRef = React.createRef();
        this.tipRef = React.createRef();
    }

    componentDidMount() {
        this.draw();
    }

    componentDidUpdate() {
        this.draw();
    }

    select(hazard, month) {
        if (this.props.setProps) {
            this.props.setProps({clickData: {hazard, month, ts: Date.now()}});
        }
    }

    draw() {
        const {
            id, data, hazards, shortLabels, colors, scale, metricLabel, valueFormat,
            selectedHazard, selectedMonth, size,
        } = this.props;

        const svg = select(this.svgRef.current);
        svg.selectAll('*').remove();
        const tip = select(this.tipRef.current);

        const outerR = size / 2 - 32;
        const innerR = outerR * 0.3;
        const ringW = (outerR - innerR) / Math.max(hazards.length, 1);
        const step = (2 * Math.PI - GAP) / 12;
        const label = h => (shortLabels && shortLabels[h]) || h;

        // ---- data: hazard x month matrix, then each cell's shown value ----
        const values = {};
        const totals = {};
        hazards.forEach(h => {
            values[h] = new Array(12).fill(0);
            totals[h] = 0;
        });
        (data || []).forEach(d => {
            const v = Number(d.value) || 0;
            if (values[d.hazard] && d.month >= 1 && d.month <= 12) {
                values[d.hazard][d.month - 1] += v;
                totals[d.hazard] += v;
            }
        });
        const cells = [];
        hazards.forEach((h, ring) => {
            for (let m = 1; m <= 12; m++) {
                const value = values[h][m - 1];
                const share = totals[h] > 0 ? value / totals[h] : 0;
                cells.push({hazard: h, ring, month: m, value, share,
                    shown: scale === 'share' ? share : value});
            }
        });
        const maxShown = cells.reduce((mx, c) => Math.max(mx, c.shown), 0) || 1;
        const color = (scale === 'share' ? scaleSequential() : scaleSequentialSqrt())
            .interpolator(interpolateRgbBasis(RAMP))
            .domain([0, maxShown]);
        const fmtShown = v => (scale === 'share' ? pct(v) : formatValue(v, valueFormat));

        const g = svg.append('g').attr('transform', `translate(${size / 2},${size / 2})`);
        const angle0 = m => GAP / 2 + (m - 1) * step;

        const cellArc = arc()
            .innerRadius(d => innerR + d.ring * ringW)
            .outerRadius(d => innerR + (d.ring + 1) * ringW)
            .startAngle(d => angle0(d.month))
            .endAngle(d => angle0(d.month) + step);

        const anySelection = Boolean(selectedHazard || selectedMonth);
        const isDimmed = d => (selectedHazard && d.hazard !== selectedHazard) ||
            (selectedMonth && d.month !== selectedMonth);

        // ---- center readout ----
        const center = g.append('g').attr('pointer-events', 'none');
        const c1 = center.append('text').attr('y', -10).attr('text-anchor', 'middle')
            .attr('font-size', 13).attr('font-weight', 600).attr('fill', INK);
        const c2 = center.append('text').attr('y', 8).attr('text-anchor', 'middle')
            .attr('font-size', 11).attr('fill', INK_2);
        const c3 = center.append('text').attr('y', 24).attr('text-anchor', 'middle')
            .attr('font-size', 11).attr('fill', INK_2);
        const setCenter = (a, b, c) => {
            c1.text(a);
            c2.text(b);
            c3.text(c);
        };
        const resetCenter = () => setCenter(metricLabel,
            scale === 'share' ? "share of each" : 'per month,', scale === 'share' ? "hazard's year" : 'all years');
        resetCenter();

        // ---- tooltip helpers ----
        const moveTip = event => {
            const box = this.boxRef.current.getBoundingClientRect();
            const tipNode = this.tipRef.current;
            const x = event.clientX - box.left;
            const y = event.clientY - box.top;
            const left = x + 14 + tipNode.offsetWidth > box.width ? x - 14 - tipNode.offsetWidth : x + 14;
            tip.style('left', `${Math.max(0, left)}px`).style('top', `${y + 14}px`);
        };
        const hideTip = () => tip.style('opacity', 0);

        // ---- hover outline drawn on top of the cells ----
        const hoverPath = g.append('path').attr('fill', 'none').attr('stroke', INK)
            .attr('stroke-width', 2).attr('pointer-events', 'none').attr('opacity', 0);

        // ---- cells ----
        g.insert('g', ':first-child')
            .selectAll('path')
            .data(cells)
            .enter()
            .append('path')
            .attr('d', cellArc)
            .attr('fill', d => (d.value > 0 ? color(d.shown) : EMPTY))
            .attr('stroke', SURFACE)
            .attr('stroke-width', 1.5)
            .attr('opacity', d => (anySelection && isDimmed(d) ? 0.25 : 1))
            .style('cursor', 'pointer')
            .on('mouseenter', (event, d) => {
                hoverPath.attr('d', cellArc(d)).attr('opacity', 1);
                setCenter(label(d.hazard), MONTHS_LONG[d.month - 1], formatValue(d.value, valueFormat));
                tip.html(
                    `<div style="display:flex;align-items:center;gap:6px;font-weight:600">` +
                    `<span style="width:10px;height:10px;border-radius:2px;background:${(colors && colors[d.hazard]) || INK_2}"></span>` +
                    `${d.hazard}</div>` +
                    `<div style="color:${INK_2}">${MONTHS_LONG[d.month - 1]}</div>` +
                    `<div>${metricLabel}: <b>${formatValue(d.value, valueFormat)}</b></div>` +
                    `<div style="color:${INK_2}">${pct(d.share)} of this hazard's year</div>`
                ).style('opacity', 1);
                moveTip(event);
            })
            .on('mousemove', moveTip)
            .on('mouseleave', () => {
                hoverPath.attr('opacity', 0);
                resetCenter();
                hideTip();
            })
            .on('click', (event, d) => this.select(d.hazard, d.month));

        // ---- selection outline (ring, wedge, or single cell) ----
        if (anySelection) {
            const ring = hazards.indexOf(selectedHazard);
            const sel = arc()
                .innerRadius(selectedHazard && ring >= 0 ? innerR + ring * ringW : innerR)
                .outerRadius(selectedHazard && ring >= 0 ? innerR + (ring + 1) * ringW : outerR)
                .startAngle(selectedMonth ? angle0(selectedMonth) : GAP / 2)
                .endAngle(selectedMonth ? angle0(selectedMonth) + step : 2 * Math.PI - GAP / 2);
            g.append('path').attr('d', sel()).attr('fill', 'none').attr('stroke', INK)
                .attr('stroke-width', 2).attr('pointer-events', 'none');
        }

        // ---- month labels (clickable) ----
        g.append('g')
            .selectAll('text')
            .data(MONTHS)
            .enter()
            .append('text')
            .attr('x', (m, i) => (outerR + 16) * Math.sin(angle0(i + 1) + step / 2))
            .attr('y', (m, i) => -(outerR + 16) * Math.cos(angle0(i + 1) + step / 2))
            .attr('text-anchor', 'middle')
            .attr('dominant-baseline', 'central')
            .attr('font-size', 12)
            .attr('font-weight', (m, i) => (selectedMonth === i + 1 ? 700 : 400))
            .attr('fill', (m, i) => (selectedMonth === i + 1 ? INK : INK_2))
            .style('cursor', 'pointer')
            .text(m => m)
            .on('click', (event, m) => this.select(null, MONTHS.indexOf(m) + 1));

        // ---- ring labels in the 12 o'clock gap (clickable) ----
        const fs = Math.min(11, ringW * 0.62);
        g.append('g')
            .selectAll('text')
            .data(hazards)
            .enter()
            .append('text')
            .attr('x', 0)
            .attr('y', (h, i) => -(innerR + (i + 0.5) * ringW))
            .attr('text-anchor', 'middle')
            .attr('dominant-baseline', 'central')
            .attr('font-size', fs)
            .attr('font-weight', h => (selectedHazard === h ? 700 : 400))
            .attr('fill', h => (selectedHazard === h ? INK : INK_2))
            .style('cursor', 'pointer')
            .text(label)
            .on('mouseenter', (event, h) => {
                tip.html(`<b>${h}</b><div style="color:${INK_2}">Click to select this hazard</div>`)
                    .style('opacity', 1);
                moveTip(event);
            })
            .on('mousemove', moveTip)
            .on('mouseleave', hideTip)
            .on('click', (event, h) => this.select(h, null));

        // ---- legend: shade scale ----
        const gradId = `${id || 'hazard-clock'}-grad`;
        const lw = Math.min(220, size * 0.45);
        const lx = size / 2 - lw / 2;
        const ly = size + 6;
        const defs = svg.append('defs');
        const grad = defs.append('linearGradient').attr('id', gradId);
        for (let i = 0; i <= 10; i++) {
            grad.append('stop').attr('offset', `${i * 10}%`).attr('stop-color', color((maxShown * i) / 10));
        }
        const legend = svg.append('g').attr('font-size', 11).attr('fill', INK_2);
        legend.append('rect').attr('x', lx).attr('y', ly).attr('width', lw).attr('height', 10)
            .attr('rx', 2).attr('fill', `url(#${gradId})`);
        legend.append('text').attr('x', lx).attr('y', ly + 24).attr('text-anchor', 'start')
            .text(scale === 'share' ? '0%' : '0');
        legend.append('text').attr('x', lx + lw).attr('y', ly + 24).attr('text-anchor', 'end')
            .text(fmtShown(maxShown));
        legend.append('text').attr('x', size / 2).attr('y', ly + 24).attr('text-anchor', 'middle')
            .text(scale === 'share' ? "share of hazard's year" : metricLabel);
        legend.append('rect').attr('x', lx - 70).attr('y', ly).attr('width', 10).attr('height', 10)
            .attr('rx', 2).attr('fill', EMPTY);
        legend.append('text').attr('x', lx - 56).attr('y', ly + 9).text('none');
    }

    render() {
        const {id, size, metricLabel} = this.props;
        return (
            <div id={id} ref={this.boxRef} style={{position: 'relative', width: '100%', maxWidth: size, margin: '0 auto'}}>
                <svg
                    ref={this.svgRef}
                    viewBox={`0 0 ${size} ${size + 40}`}
                    style={{width: '100%', height: 'auto', display: 'block',
                        fontFamily: 'inherit'}}
                    role="img"
                    aria-label={`Hazard clock: ${metricLabel} by month (around the circle) and hazard group (rings)`}
                />
                <div
                    ref={this.tipRef}
                    style={{
                        position: 'absolute', pointerEvents: 'none', opacity: 0, background: SURFACE,
                        color: INK, border: '1px solid #d9d9d6', borderRadius: 6, padding: '6px 9px',
                        fontSize: 12, lineHeight: 1.45, boxShadow: '0 2px 8px rgba(0,0,0,.12)',
                        whiteSpace: 'nowrap', zIndex: 10, transition: 'opacity .1s',
                    }}
                />
            </div>
        );
    }
}

HazardClock.defaultProps = {
    data: [],
    hazards: [],
    shortLabels: {},
    colors: {},
    scale: 'share',
    metricLabel: 'Value',
    valueFormat: 'number',
    selectedHazard: null,
    selectedMonth: null,
    clickData: null,
    size: 520,
};

HazardClock.propTypes = {
    /**
     * The ID used to identify this component in Dash callbacks.
     */
    id: PropTypes.string,

    /**
     * Cells to draw: a list of {hazard, month (1-12), value}.
     */
    data: PropTypes.arrayOf(PropTypes.shape({
        hazard: PropTypes.string,
        month: PropTypes.number,
        value: PropTypes.number,
    })),

    /**
     * Hazard groups in ring order, innermost first.
     */
    hazards: PropTypes.arrayOf(PropTypes.string),

    /**
     * Optional short names for the ring labels, keyed by hazard.
     */
    shortLabels: PropTypes.object,

    /**
     * Hazard colors (hex), keyed by hazard; used for the swatch in the tooltip.
     */
    colors: PropTypes.object,

    /**
     * 'share' shades each cell by its share of the hazard's year (seasonal shape);
     * 'absolute' shades by the raw metric value (square-root scale).
     */
    scale: PropTypes.oneOf(['share', 'absolute']),

    /**
     * Name of the metric, shown in the center, tooltip and legend.
     */
    metricLabel: PropTypes.string,

    /**
     * How to format values: 'usd' ($1.2B) or 'number' (1,234).
     */
    valueFormat: PropTypes.oneOf(['usd', 'number']),

    /**
     * Hazard to highlight (others are dimmed).
     */
    selectedHazard: PropTypes.string,

    /**
     * Month (1-12) to highlight (others are dimmed).
     */
    selectedMonth: PropTypes.number,

    /**
     * Set by the component on click: {hazard, month, ts}. hazard or month is null when a
     * month label or a ring label was clicked; ts makes repeated clicks fire a callback.
     */
    clickData: PropTypes.object,

    /**
     * Width of the drawing in pixels (it scales down to fit its container).
     */
    size: PropTypes.number,

    /**
     * Dash-assigned callback that should be called to report property changes
     * to Dash, to make them available for callbacks.
     */
    setProps: PropTypes.func,
};
