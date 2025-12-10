const Footer = () => {
    const currentYear = new Date().getFullYear();

    return (
        <footer className="py-8 px-4 bg-primary text-primary-foreground">
            <div className="container mx-auto max-w-6xl text-center">
                <p className="text-sm">
                    © {currentYear} Rainfall Prediction System. Built with React, Python & Machine
                    Learning.
                </p>
            </div>
        </footer>
    );
};

export default Footer;
