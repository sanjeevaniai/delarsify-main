import { Card, CardContent } from '@/components/ui/card';

const TeamSection = () => {
  const teamMembers = [
    {
      name: "Suneeta Modekurty",
      role: "Founder & CEO",
      image: "/Suneeta.png",
    },
    {
      name: "Nithin Bolla, PharmD, MSHI",
      role: "Sr. Clinical Data Analyst",
      image: "/Nithin.jpeg",
    },
    {
      name: "Marie Gorski, MFN, RD, LD",
      role: "Chief Clinical Nutrition Advisor",
      image: "/marie.png",
    },
  ];

  return (
    <section className="py-20 px-4 bg-background">
      <div className="max-w-7xl mx-auto">
        <div className="text-center mb-16">
          <h2 className="text-4xl font-bold mb-6 text-primary">
            Our Team
          </h2>
          <p className="text-xl text-muted-foreground max-w-3xl mx-auto">
            The people behind DeLARSify — combining clinical expertise, data science, and lived
            experience to support cancer survivorship.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-8 max-w-5xl mx-auto">
          {teamMembers.map((member) => (
            <Card
              key={member.name}
              className="glass-card border-border hover:shadow-lg transition-all duration-200"
            >
              <CardContent className="p-8 flex flex-col items-center text-center">
                <img
                  src={member.image}
                  alt={member.name}
                  className="w-32 h-32 rounded-full object-cover object-top border-4 border-primary/20 shadow-md mb-5"
                />
                <h3 className="text-lg font-bold text-foreground">
                  {member.name}
                </h3>
                <p className="text-sm text-muted-foreground mt-1">
                  {member.role}
                </p>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </section>
  );
};

export default TeamSection;
