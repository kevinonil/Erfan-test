<?php
if (!defined('ABSPATH')) exit;
function erfan_tools_setup(){
 add_theme_support('title-tag');
 add_theme_support('post-thumbnails');
 add_theme_support('html5',array('search-form','comment-form','comment-list','gallery','caption','style','script'));
 add_theme_support('custom-logo',array('height'=>80,'width'=>240,'flex-height'=>true,'flex-width'=>true));
 add_theme_support('woocommerce');
 register_nav_menus(array('primary'=>'منوی اصلی'));
}
add_action('after_setup_theme','erfan_tools_setup');
function erfan_tools_styles(){
 wp_enqueue_style('erfan-tools-font','https://fonts.googleapis.com/css2?family=Vazirmatn:wght@400;500;600;700;800;900&display=swap',array(),null);
 wp_enqueue_style('erfan-tools-style',get_stylesheet_uri(),array('erfan-tools-font'),'1.0.0');
}
add_action('wp_enqueue_scripts','erfan_tools_styles');
