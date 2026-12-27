
from os_ken.base import app_manager
from os_ken.controller import ofp_event
from os_ken.controller.handler import (
    CONFIG_DISPATCHER,
    MAIN_DISPATCHER,
    set_ev_cls
)
from os_ken.ofproto import ofproto_v1_3
from os_ken.lib.packet import packet
from os_ken.lib.packet import ethernet
from os_ken.lib.packet import ether_types
from os_ken.lib.packet import ipv4
from os_ken.lib.packet import tcp
from os_ken.lib.packet import udp


class LearningSwitch13(app_manager.OSKenApp):

    OFP_VERSIONS = [ofproto_v1_3.OFP_VERSION]

    def __init__(self, *args, **kwargs):
        super(LearningSwitch13, self).__init__(*args, **kwargs)
        self.mac_to_port = {}
        self.classified_flows = set()

    def add_flow(self, datapath, priority, match, actions):
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser

        instructions = [
            parser.OFPInstructionActions(
                ofproto.OFPIT_APPLY_ACTIONS,
                actions
            )
        ]

        mod = parser.OFPFlowMod(
            datapath=datapath,
            priority=priority,
            match=match,
            instructions=instructions
        )

        datapath.send_msg(mod)

    @set_ev_cls(ofp_event.EventOFPSwitchFeatures, CONFIG_DISPATCHER)
    def switch_features_handler(self, ev):
        datapath = ev.msg.datapath
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser

        match = parser.OFPMatch()

        actions = [
            parser.OFPActionOutput(
                ofproto.OFPP_CONTROLLER,
                ofproto.OFPCML_NO_BUFFER
            )
        ]

        self.add_flow(datapath, 0, match, actions)

        self.logger.info(
            "Switch connected: datapath_id=%016x",
            datapath.id
        )

    @set_ev_cls(ofp_event.EventOFPPacketIn, MAIN_DISPATCHER)
    def packet_in_handler(self, ev):

        msg = ev.msg
        datapath = msg.datapath
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser

        dpid = datapath.id
        in_port = msg.match['in_port']

        pkt = packet.Packet(msg.data)

        eth = pkt.get_protocol(ethernet.ethernet)

        if eth is None:
            return

        if eth.ethertype == ether_types.ETH_TYPE_LLDP:
            return

        src = eth.src
        dst = eth.dst

        # Learn source MAC address
        self.mac_to_port.setdefault(dpid, {})
        self.mac_to_port[dpid][src] = in_port

        # Identify destination output port
        out_port = self.mac_to_port[dpid].get(
            dst,
            ofproto.OFPP_FLOOD
        )

        actions = [parser.OFPActionOutput(out_port)]

        # Traffic classification
        ip_header = pkt.get_protocol(ipv4.ipv4)

        if ip_header:
            tcp_header = pkt.get_protocol(tcp.tcp)
            udp_header = pkt.get_protocol(udp.udp)

            traffic_class = "OTHER"
            protocol_number = ip_header.proto
            source_port = None
            destination_port = None

            if tcp_header:
                traffic_class = "TCP"
                source_port = tcp_header.src_port
                destination_port = tcp_header.dst_port

            elif udp_header:
                traffic_class = "UDP"
                source_port = udp_header.src_port
                destination_port = udp_header.dst_port

            flow_key = (
                dpid,
                ip_header.src,
                ip_header.dst,
                protocol_number,
                source_port,
                destination_port
            )

            if flow_key not in self.classified_flows:
                self.classified_flows.add(flow_key)

                self.logger.info(
                    "TRAFFIC CLASSIFICATION: class=%s "
                    "src_ip=%s dst_ip=%s "
                    "src_port=%s dst_port=%s dpid=%016x",
                    traffic_class,
                    ip_header.src,
                    ip_header.dst,
                    source_port,
                    destination_port,
                    dpid
                )

            # Install differentiated forwarding rules
            if out_port != ofproto.OFPP_FLOOD:

                if traffic_class == "TCP":
                    priority = 20

                    match = parser.OFPMatch(
                        in_port=in_port,
                        eth_type=ether_types.ETH_TYPE_IP,
                        ip_proto=6,
                        ipv4_src=ip_header.src,
                        ipv4_dst=ip_header.dst,
                        tcp_src=source_port,
                        tcp_dst=destination_port
                    )

                elif traffic_class == "UDP":
                    priority = 30

                    match = parser.OFPMatch(
                        in_port=in_port,
                        eth_type=ether_types.ETH_TYPE_IP,
                        ip_proto=17,
                        ipv4_src=ip_header.src,
                        ipv4_dst=ip_header.dst,
                        udp_src=source_port,
                        udp_dst=destination_port
                    )

                else:
                    priority = 1

                    match = parser.OFPMatch(
                        in_port=in_port,
                        eth_dst=dst
                    )

                self.add_flow(
                    datapath,
                    priority,
                    match,
                    actions
                )

        # Preserve ordinary MAC-learning forwarding
        elif out_port != ofproto.OFPP_FLOOD:

            match = parser.OFPMatch(
                in_port=in_port,
                eth_dst=dst
            )

            self.add_flow(
                datapath,
                1,
                match,
                actions
            )

        # Forward packet
        data = None

        if msg.buffer_id == ofproto.OFP_NO_BUFFER:
            data = msg.data

        out = parser.OFPPacketOut(
            datapath=datapath,
            buffer_id=msg.buffer_id,
            in_port=in_port,
            actions=actions,
            data=data
        )

        datapath.send_msg(out)
